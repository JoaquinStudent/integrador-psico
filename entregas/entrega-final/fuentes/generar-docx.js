// Convierte los .md de esta carpeta en los .docx de la entrega final.
// Uso:  node generar-docx.js            (genera los tres documentos)
// Requiere el paquete npm "docx" (npm install docx).
//
// Dialecto de Markdown soportado (a propósito, pequeño):
//   # / ## / ### / ####       títulos (el # abre página nueva)
//   párrafos, **negrita**, *cursiva*, `código`, ==resaltado amarillo== (para completar)
//   - viñetas (anidadas con 2 espacios) · 1. listas numeradas
//   | tablas | con | cabecera |
//   ![Pie de figura](ruta/imagen.png){w=15}   ancho en cm (opcional)
//   > nota destacada
//   [[TOC]] índice · [[PAGEBREAK]] salto de página

const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, ShadingType, BorderStyle, ImageRun, PageBreak, TableOfContents, Footer, Header,
  PageNumber, LevelFormat, TabStopType,
} = require("docx");

const FONT = "Arial";
const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1417; // A4, márgenes de 2,5 cm
const CONTENT_W = PAGE_W - 2 * MARGIN;              // 9072 dxa = 16 cm
const DIR = __dirname;
const OUT = path.join(DIR, "..");

const AUTORES = [
  "Bernable Pantaleon, Yefrei Eyder",
  "Diaz Fernandez, Jose Eduardo",
  "Arias Yaranga, Iam Kaled Fabricio",
  "Tuppia Lozano, Jonathan Edilson",
  "Chaparro Villavicencio, Joaquin Sebastian",
];
const TITULO = "«Implementación de una aplicación web para reducir el tiempo de elaboración de informes de tests proyectivos de dibujo en la práctica psicológica, Lima, 2026.»";

const DOCS = [
  { md: "1-informe-final.md", out: "1. Informe/Informe Final - Psicograma.docx", tipo: "INFORME FINAL DEL PROYECTO", corto: "Informe final · Psicograma" },
  { md: "2-manual-de-usuario.md", out: "2. Manual de usuario/Manual de Usuario - Psicograma.docx", tipo: "MANUAL DE USUARIO", corto: "Manual de usuario · Psicograma" },
  { md: "3-diccionario-de-datos.md", out: "3. Diccionario de datos/Diccionario de Datos - Psicograma.docx", tipo: "DICCIONARIO DE DATOS", corto: "Diccionario de datos · Psicograma" },
];

// ---------- utilidades ----------
function imageSize(buf) {
  if (buf[0] === 0x89 && buf[1] === 0x50) return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20), type: "png" };
  let i = 2; // JPEG: buscar SOFn
  while (i < buf.length) {
    if (buf[i] !== 0xff) { i++; continue; }
    const m = buf[i + 1];
    if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc)
      return { h: buf.readUInt16BE(i + 5), w: buf.readUInt16BE(i + 7), type: "jpg" };
    i += 2 + buf.readUInt16BE(i + 2);
  }
  throw new Error("formato de imagen no reconocido");
}

function runs(text, base = {}) {
  // **negrita**, *cursiva*, `código`, ==resaltado==
  const out = [];
  const re = /(\*\*[^*]+\*\*|==[^=]+==|`[^`]+`|\*[^*\s][^*]*\*)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(...runs(t.slice(2, -2), { ...base, bold: true }));
    else if (t.startsWith("==")) out.push(new TextRun({ text: t.slice(2, -2), ...base, highlight: "yellow" }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), ...base, font: "Consolas", size: (base.size || 22) - 2 }));
    else out.push(new TextRun({ text: t.slice(1, -1), ...base, italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

const border = { style: BorderStyle.SINGLE, size: 4, color: "A6A6A6" };
const borders = { top: border, bottom: border, left: border, right: border };

function table(rows) {
  const ncol = rows[0].length;
  // anchos proporcionales al contenido, con mínimo
  const len = Array(ncol).fill(0);
  rows.forEach(r => r.forEach((c, j) => { len[j] = Math.max(len[j], Math.min(c.replace(/[*=`]/g, "").length, 60)); }));
  const weights = len.map(l => Math.max(l, 6));
  const sum = weights.reduce((a, b) => a + b, 0);
  const widths = weights.map(w => Math.floor((w / sum) * CONTENT_W));
  widths[ncol - 1] += CONTENT_W - widths.reduce((a, b) => a + b, 0);
  const size = ncol >= 6 ? 16 : 18;
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({
      tableHeader: i === 0,
      cantSplit: true,
      children: r.map((c, j) => new TableCell({
        borders,
        width: { size: widths[j], type: WidthType.DXA },
        shading: i === 0 ? { fill: "2E2A5E", type: ShadingType.CLEAR, color: "auto" } : (i % 2 === 0 ? { fill: "F3F2F8", type: ShadingType.CLEAR, color: "auto" } : undefined),
        margins: { top: 50, bottom: 50, left: 90, right: 90 },
        children: c.split("<br>").map(part => new Paragraph({
          spacing: { before: 0, after: 0, line: 240 },
          children: runs(part.trim(), i === 0 ? { bold: true, color: "FFFFFF", size } : { size }),
        })),
      })),
    })),
  });
}

function splitRow(line) {
  return line.trim().replace(/^\|/, "").replace(/\|$/, "").split(/(?<!\\)\|/).map(c => c.trim().replace(/\\\|/g, "|"));
}

let figCount = 0;
function convert(md, baseDir) {
  const lines = md.replace(/\r/g, "").split("\n");
  const blocks = [];
  let firstH1 = true;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line.trim()) continue;
    if (line.trim() === "[[TOC]]") {
      blocks.push(new Paragraph({ children: [new TextRun({ text: "ÍNDICE", bold: true, size: 28, font: FONT })], alignment: AlignmentType.CENTER, spacing: { after: 240 } }));
      blocks.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-3" }));
      blocks.push(new Paragraph({ children: [new TextRun({ text: "(Si el índice aparece vacío: clic derecho sobre él → Actualizar campos → Actualizar toda la tabla.)", italics: true, size: 16, color: "808080" })] }));
      continue;
    }
    if (line.trim() === "[[PAGEBREAK]]") { blocks.push(new Paragraph({ children: [new PageBreak()] })); continue; }
    const h = line.match(/^(#{1,4})\s+(.*)$/);
    if (h) {
      const lvl = h[1].length;
      const heading = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3, HeadingLevel.HEADING_4][lvl - 1];
      blocks.push(new Paragraph({ heading, pageBreakBefore: lvl === 1 && !firstH1, children: runs(h[2]) }));
      if (lvl === 1) firstH1 = false;
      continue;
    }
    const img = line.match(/^!\[(.*?)\]\((.*?)\)(\{w=([\d.]+)\})?\s*$/);
    if (img) {
      const file = path.join(baseDir, img[2]);
      const buf = fs.readFileSync(file);
      const s = imageSize(buf);
      const maxCm = img[4] ? parseFloat(img[4]) : 16;
      let wPx = maxCm * 37.8; // 96 dpi
      let hPx = wPx * s.h / s.w;
      if (hPx > 21 * 37.8) { hPx = 21 * 37.8; wPx = hPx * s.w / s.h; }
      blocks.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
        children: [new ImageRun({ data: buf, type: s.type, transformation: { width: Math.round(wPx), height: Math.round(hPx) }, altText: { title: img[1], description: img[1], name: path.basename(file) } })] }));
      figCount++;
      blocks.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
        children: [new TextRun({ text: `Figura ${figCount}. `, bold: true, size: 18 }), ...runs(img[1], { italics: true, size: 18 })] }));
      continue;
    }
    if (line.startsWith("|")) {
      const rows = [];
      while (i < lines.length && lines[i].startsWith("|")) {
        if (!/^\|[\s:|-]+\|?\s*$/.test(lines[i])) rows.push(splitRow(lines[i]));
        i++;
      }
      i--;
      blocks.push(table(rows));
      blocks.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
      continue;
    }
    if (line.startsWith(">")) {
      const txt = [];
      while (i < lines.length && lines[i].startsWith(">")) { txt.push(lines[i].replace(/^>\s?/, "")); i++; }
      i--;
      txt.join("\n").split(/\n\s*\n/).forEach(p => blocks.push(new Paragraph({
        shading: { fill: "EEF0FA", type: ShadingType.CLEAR, color: "auto" },
        border: { left: { style: BorderStyle.SINGLE, size: 18, color: "4B3F99", space: 8 } },
        indent: { left: 200, right: 100 }, spacing: { before: 80, after: 160 },
        children: runs(p.replace(/\n/g, " "), { size: 20 }),
      })));
      continue;
    }
    const li = line.match(/^(\s*)- (.*)$/);
    if (li) {
      blocks.push(new Paragraph({ numbering: { reference: "vinetas", level: Math.min(Math.floor(li[1].length / 2), 2) }, spacing: { after: 60 }, children: runs(li[2]) }));
      continue;
    }
    const ol = line.match(/^(\s*)(\d+)\. (.*)$/);
    if (ol) {
      const ind = 360 + Math.floor(ol[1].length / 2) * 360;
      blocks.push(new Paragraph({ indent: { left: ind + 360, hanging: 360 }, spacing: { after: 60 },
        tabStops: [{ type: TabStopType.LEFT, position: ind + 360 }], children: [new TextRun(`${ol[2]}.\t`), ...runs(ol[3])] }));
      continue;
    }
    // párrafo: une líneas consecutivas
    const para = [line.trim()];
    while (i + 1 < lines.length && lines[i + 1].trim() && !/^(#|\||!\[|>|\s*- |\s*\d+\. |\[\[)/.test(lines[i + 1])) { para.push(lines[++i].trim()); }
    blocks.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 140 }, children: runs(para.join(" ")) }));
  }
  return blocks;
}

function cover(doc) {
  const c = (text, opts = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: opts.after ?? 120 }, children: [new TextRun({ text, font: FONT, ...opts })] });
  const logo = fs.readFileSync(path.join(DIR, "img", "logo.png"));
  const s = imageSize(logo);
  return [
    c("UNIVERSIDAD TECNOLÓGICA DEL PERÚ", { bold: true, size: 28, after: 60 }),
    c("Facultad de Ingeniería", { size: 24, after: 400 }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 300 }, children: [new ImageRun({ data: logo, type: s.type, transformation: { width: 110, height: Math.round(110 * s.h / s.w) }, altText: { title: "Logo", description: "Logo de Psicograma", name: "logo" } })] }),
    c(doc.tipo, { bold: true, size: 36, color: "2E2A5E", after: 300 }),
    c("Título", { bold: true, size: 22, after: 60 }),
    c(TITULO, { size: 24, after: 400 }),
    c("Autores:", { bold: true, size: 22, after: 60 }),
    ...AUTORES.map(a => c(a, { size: 22, after: 20 })),
    c("", { after: 300 }),
    c("Curso: Integrador I: Sistemas – Software", { size: 22, after: 40 }),
    c("Sección: 38195", { size: 22, after: 40 }),
    c("Entidad usuaria: Centro Psicológico Ser Integral E.I.R.L.", { size: 22, after: 300 }),
    c("Lima – Perú, 2026", { bold: true, size: 22 }),
    new Paragraph({ children: [new PageBreak()] }),
  ];
}

async function build(doc) {
  figCount = 0;
  const md = fs.readFileSync(path.join(DIR, doc.md), "utf8");
  const d = new Document({
    creator: "Grupo 01 – Integrador I",
    title: doc.tipo + " – Psicograma",
    features: { updateFields: true },
    styles: {
      default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { line: 276 } } } },
      paragraphStyles: [
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 30, bold: true, color: "2E2A5E" }, paragraph: { spacing: { before: 0, after: 240 }, keepNext: true, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 26, bold: true, color: "2E2A5E" }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
        { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 23, bold: true, color: "4B3F99" }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 2 } },
        { id: "Heading4", name: "Heading 4", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { font: FONT, size: 22, bold: true, italics: true, color: "333333" }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true, outlineLevel: 3 } },
      ],
    },
    numbering: { config: [{ reference: "vinetas", levels: [0, 1, 2].map(l => ({
      level: l, format: LevelFormat.BULLET, text: ["•", "◦", "▪"][l], alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720 + l * 360, hanging: 360 } } } })) }] },
    sections: [
      { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
        children: cover(doc) },
      { properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN }, pageNumbers: { start: 1 } } },
        headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "A6A6A6", space: 4 } }, children: [new TextRun({ text: doc.corto, size: 16, color: "808080" })] })] }) },
        footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18 })] })] }) },
        children: convert(md, DIR) },
    ],
  });
  const target = path.join(OUT, doc.out);
  fs.writeFileSync(target, await Packer.toBuffer(d));
  console.log("OK", doc.out, `(${figCount} figuras)`);
}

(async () => {
  const only = process.argv[2];
  for (const doc of DOCS) if (!only || doc.md.startsWith(only)) await build(doc);
})().catch(e => { console.error(e); process.exit(1); });

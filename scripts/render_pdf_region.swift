// Render one rectangle of one PDF page to PNG with macOS PDFKit (no downloads).
// usage: swift scripts/render_pdf_region.swift <pdf> <page 1-based> <x0> <y0> <x1> <y1> <pixels per point> <out.png>
// x/y are PDF points with the origin at the page's bottom-left, as in plan-vectors.json and D002.
import AppKit
import PDFKit

let args = CommandLine.arguments
guard args.count == 9, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])),
      let pageNumber = Int(args[2]), let page = doc.page(at: pageNumber - 1),
      let x0 = Double(args[3]), let y0 = Double(args[4]), let x1 = Double(args[5]), let y1 = Double(args[6]),
      let scale = Double(args[7]) else {
    FileHandle.standardError.write("usage: render_pdf_region.swift <pdf> <page> <x0> <y0> <x1> <y1> <px/pt> <out.png>\n".data(using: .utf8)!)
    exit(1)
}
let width = Int((x1 - x0) * scale), height = Int((y1 - y0) * scale)
guard let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height, bitsPerSample: 8,
                                 samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                                 bytesPerRow: 0, bitsPerPixel: 0),
      let context = NSGraphicsContext(bitmapImageRep: rep) else { exit(1) }
let cg = context.cgContext
cg.setFillColor(NSColor.white.cgColor)
cg.fill(CGRect(x: 0, y: 0, width: width, height: height))
cg.scaleBy(x: CGFloat(scale), y: CGFloat(scale))
cg.translateBy(x: CGFloat(-x0), y: CGFloat(-y0))
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = context
page.draw(with: .mediaBox, to: cg)
NSGraphicsContext.restoreGraphicsState()
guard let png = rep.representation(using: .png, properties: [:]) else { exit(1) }
try png.write(to: URL(fileURLWithPath: args[8]))
print("\(width)x\(height) px written to \(args[8])")

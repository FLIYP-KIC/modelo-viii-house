// Render each PDF page to PNG and dump its text, using macOS PDFKit only.
// usage: swift render_pdf.swift <pdf> <outdir> <maxWidthPx>
import AppKit
import PDFKit

let args = CommandLine.arguments
guard args.count == 4, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage: render_pdf.swift <pdf> <outdir> <maxWidthPx>\n".data(using: .utf8)!)
    exit(1)
}
let outDir = URL(fileURLWithPath: args[2])
let maxWidth = CGFloat(Double(args[3]) ?? 2400)
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

for index in 0..<doc.pageCount {
    guard let page = doc.page(at: index) else { continue }
    let box = page.bounds(for: .mediaBox)
    let scale = maxWidth / box.width
    let size = NSSize(width: box.width * scale, height: box.height * scale)
    let image = page.thumbnail(of: size, for: .mediaBox)
    let number = String(format: "%02d", index + 1)
    if let tiff = image.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
       let png = rep.representation(using: .png, properties: [:]) {
        try? png.write(to: outDir.appendingPathComponent("page-\(number).png"))
    }
    let text = page.string ?? ""
    try? text.write(to: outDir.appendingPathComponent("page-\(number).txt"), atomically: true, encoding: .utf8)
    print("page \(index + 1): \(Int(box.width))x\(Int(box.height)) pt, rotation \(page.rotation), text chars \(text.count)")
}

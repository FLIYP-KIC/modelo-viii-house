// Assemble the film from its cut list (scripts/film_cut.py): every frame's picture, fade, opening title and end card,
// with the score as AAC stereo, into one H.264 MP4; then decode every video frame and the whole audio track back
// (S19 step 3, D065). macOS AVFoundation, CoreGraphics, CoreText and CoreImage only: no FFmpeg, no download. The sibling
// of scripts/encode_clip.swift, which encodes one shot without sound or text.
//
// usage: swift scripts/assemble_film.swift --cut <cut.json> --out <film.mp4> [--size <W>x<H>] [--bitrate <bits/s>]
//          [--sheet <file.jpg>] [--report <file.json>]
//
// The cut list names each frame's picture under its frames_root (or none: black), the picture's opacity over black,
// and the title's and end card's opacity. The text is drawn here with the fonts the cut names (fonts that come with
// macOS); a font that is missing, or a line wider than 90 % of the picture, stops the run. --size scales the video
// (aspect kept) for a proxy, with --bitrate (the cut's proxy rate, 2 Mbps); otherwise the cut's video_bitrate_bps. The
// video is tagged BT.709, as S11's approved clip. The check after writing reads the file back with AVAssetReader (the
// substitute for FFmpeg's full decode in docs/VALIDATION.md) and fails unless the frame count, size, frame rate, both
// durations, the audio's channels and rate match, the frames meant to be black (the first and the last) are, and the end
// card shows its text. The report is JSON on standard output (and in --report), with the mean colour of the cut's
// probe and sheet frames, so a test can check the order and the fades; the contact sheet shows the sheet frames. Exit
// status 0 only when everything passed; on any failure the new file is removed, so a rerun is not blocked. An existing
// --out, --sheet or --report is never replaced.
import AVFoundation
import CoreGraphics
import CoreImage
import CoreText
import Foundation
import ImageIO
import UniformTypeIdentifiers

struct Options {
    var cut = ""
    var out = ""
    var size: (Int, Int)? = nil
    var bitrate = 0
    var sheet: String? = nil
    var report: String? = nil
}

struct TypeStyle: Decodable {
    let font: String
    let size: Double
    let lineFont: String
    let lineSize: Double
    let shadow: Bool
}

struct Card: Decodable {
    let lines: [String]
    let type: TypeStyle
}

struct Row: Decodable {
    let picture: String?
    let pictureAlpha: Double
    let titleAlpha: Double
    let cardAlpha: Double
}

struct Music: Decodable {
    let file: String
    let channels: Int
    let sampleRateHz: Int
    let seconds: Double
}

struct SheetEntry: Decodable {
    let frame: Int
    let label: String
}

struct Expected: Decodable {
    let frames: Int
    let durationS: Double
    let audioS: Double
}

struct Cut: Decodable {
    let schema: Int
    let framesRoot: String
    let fps: Int
    let sizePx: [Int]
    let title: Card
    let card: Card
    let music: Music
    let audioBitrateBps: Int
    let videoBitrateBps: Int
    let sheet: [SheetEntry]
    let sheetColumns: Int
    let probes: [SheetEntry]
    let expected: Expected
    let frames: [Row]
}

enum Limits {
    static let maxLineWidth = 0.9  // of the picture's width
    static let blackFrameMean = 0.01  // frames meant to be black: the first (faded from black) and the last
    static let stallSeconds = 120.0  // neither input ready for this long: the writer is stuck
    static let cardTextMax = 0.4  // the end card's brightest pixel: its white text, greyed when a small proxy
                                  // shrinks it (64 x 36 reads 0.6); a black card without text reads near 0
    static let audioToleranceS = 0.05  // AAC works in 1,024-sample blocks (21 ms at 48 kHz)
    static let audibleDbfs = -40.0  // the score peaks near -13 dBFS; silence would be far below this
}

/// The MP4 being written, removed again on any failure so a rerun is not blocked by a half-written file.
nonisolated(unsafe) var partialOutput: URL? = nil

func fail(_ message: String, status: Int32 = 1) -> Never {
    if let url = partialOutput { try? FileManager.default.removeItem(at: url) }
    FileHandle.standardError.write("assemble_film: \(message)\n".data(using: .utf8)!)
    exit(status)
}

func parse(_ args: [String]) -> Options {
    var options = Options()
    var index = 1
    func value() -> String {
        index += 1
        guard index < args.count else { fail("\(args[index - 1]) needs a value") }
        return args[index]
    }
    while index < args.count {
        switch args[index] {
        case "--cut": options.cut = value()
        case "--out": options.out = value()
        case "--bitrate": options.bitrate = Int(value()) ?? -1
        case "--sheet": options.sheet = value()
        case "--report": options.report = value()
        case "--size":
            let parts = value().split(separator: "x").compactMap { Int($0) }
            guard parts.count == 2 else { fail("--size takes WIDTHxHEIGHT, for example 640x360") }
            options.size = (parts[0], parts[1])
        default: fail("unknown option \(args[index])")
        }
        index += 1
    }
    guard !options.cut.isEmpty, !options.out.isEmpty else { fail("--cut and --out are required") }
    guard options.bitrate >= 0 else { fail("--bitrate must be a whole number of bits per second") }
    if let (w, h) = options.size, !(16...7680).contains(w) || !(16...7680).contains(h) || w % 2 != 0 || h % 2 != 0 {
        fail("--size must be even numbers 16-7680")
    }
    return options
}

/// The cut list, checked: its shape, every opacity 0-1, and picture paths that stay inside frames_root.
func loadCut(_ path: String) -> Cut {
    guard let data = FileManager.default.contents(atPath: path) else { fail("cannot read \(path)") }
    let decoder = JSONDecoder()
    decoder.keyDecodingStrategy = .convertFromSnakeCase
    let cut: Cut
    do { cut = try decoder.decode(Cut.self, from: data) } catch { fail("\(path) is not a cut list: \(error)") }
    guard cut.schema == 1 else { fail("cut list schema \(cut.schema); this script reads 1") }
    guard (1...120).contains(cut.fps), cut.sizePx.count == 2, cut.sizePx.allSatisfy({ (16...7680).contains($0) && $0 % 2 == 0 })
    else { fail("the cut's fps or size_px is out of range") }
    guard cut.frames.count == cut.expected.frames, cut.frames.count >= 2 else {
        fail("the cut lists \(cut.frames.count) frames and expects \(cut.expected.frames)")
    }
    let unit = 0.0...1.0
    for (index, row) in cut.frames.enumerated() {
        guard unit.contains(row.pictureAlpha), unit.contains(row.titleAlpha), unit.contains(row.cardAlpha) else {
            fail("frame \(index): an opacity is outside 0-1")
        }
        if let picture = row.picture, picture.hasPrefix("/") || picture.split(separator: "/").contains("..") {
            fail("frame \(index): \(picture) must be a path inside frames_root")
        }
    }
    guard (cut.sheet + cut.probes).allSatisfy({ (0..<cut.frames.count).contains($0.frame) }),
          (1...12).contains(cut.sheetColumns) else { fail("the cut's sheet or probe frames, or its columns, are out of range") }
    guard (100_000...100_000_000).contains(cut.videoBitrateBps) else { fail("the cut's video_bitrate_bps is out of range") }
    return cut
}

func loadImage(_ url: URL) -> CGImage {
    guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else { fail("cannot read \(url.path)") }
    return image
}

func font(_ name: String, points: CGFloat) -> CTFont {
    let made = CTFontCreateWithName(name as CFString, points, nil)
    let got = CTFontCopyPostScriptName(made) as String
    guard got == name else { fail("the font \(name) is not on this Mac (macOS gave \(got)); nothing was written") }
    return made
}

/// A card's text, centred on a transparent picture of the film's size: the first line large, the rest smaller.
func textLayer(_ card: Card, width: Int, height: Int, lineGray: CGFloat) -> CGImage {
    let h = CGFloat(height)
    let first = font(card.type.font, points: CGFloat(card.type.size) * h)
    let rest = font(card.type.lineFont, points: CGFloat(card.type.lineSize) * h)
    var lines: [(CTLine, CGFloat, CGFloat, CGFloat)] = []  // line, width, ascent, descent
    for (index, text) in card.lines.enumerated() {
        let gray: CGFloat = index == 0 ? 1 : lineGray
        let attributed = NSAttributedString(string: text, attributes: [
            NSAttributedString.Key(kCTFontAttributeName as String): index == 0 ? first : rest,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: gray, alpha: 1)])
        let line = CTLineCreateWithAttributedString(attributed)
        var ascent: CGFloat = 0, descent: CGFloat = 0, leading: CGFloat = 0
        let lineWidth = CGFloat(CTLineGetTypographicBounds(line, &ascent, &descent, &leading))
        guard lineWidth <= CGFloat(Limits.maxLineWidth) * CGFloat(width) else {
            fail("\"\(text)\" is \(Int(lineWidth)) px wide, more than 90 % of \(width) px; shorten it or make it smaller")
        }
        lines.append((line, lineWidth, ascent, descent))
    }
    let gapAfterFirst = CGFloat(card.type.size) * h * 0.35, gap = CGFloat(card.type.lineSize) * h * 0.55
    let block = lines.reduce(0) { $0 + $1.2 + $1.3 } + (lines.count > 1 ? gapAfterFirst + gap * CGFloat(lines.count - 2) : 0)
    guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { fail("cannot draw the text") }
    if card.type.shadow {
        context.setShadow(offset: CGSize(width: 0, height: -0.002 * h), blur: 0.012 * h, color: CGColor(gray: 0, alpha: 0.65))
    }
    var top = (h + block) / 2  // CoreGraphics counts up from the bottom
    for (index, (line, lineWidth, ascent, descent)) in lines.enumerated() {
        context.textPosition = CGPoint(x: (CGFloat(width) - lineWidth) / 2, y: top - ascent)
        CTLineDraw(line, context)
        top -= ascent + descent + (index == 0 ? gapAfterFirst : gap)
    }
    guard let image = context.makeImage() else { fail("cannot draw the text") }
    return image
}

func videoSettings(_ options: Options, cut: Cut, width: Int, height: Int) -> [String: Any] {
    var compression: [String: Any] = [AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
                                      AVVideoMaxKeyFrameIntervalKey: cut.fps]
    compression[AVVideoAverageBitRateKey] = options.bitrate > 0 ? options.bitrate : cut.videoBitrateBps
    var settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: compression,
        AVVideoColorPropertiesKey: [AVVideoColorPrimariesKey: AVVideoColorPrimaries_ITU_R_709_2,
                                    AVVideoTransferFunctionKey: AVVideoTransferFunction_ITU_R_709_2,
                                    AVVideoYCbCrMatrixKey: AVVideoYCbCrMatrix_ITU_R_709_2]]
    if [width, height] != cut.sizePx { settings[AVVideoScalingModeKey] = AVVideoScalingModeResizeAspect }
    return settings
}

func audioSettings(_ cut: Cut) -> [String: Any] {
    var layout = AudioChannelLayout()
    layout.mChannelLayoutTag = kAudioChannelLayoutTag_Stereo
    return [AVFormatIDKey: kAudioFormatMPEG4AAC, AVNumberOfChannelsKey: cut.music.channels,
            AVSampleRateKey: cut.music.sampleRateHz, AVEncoderBitRateKey: cut.audioBitrateBps,
            AVChannelLayoutKey: Data(bytes: &layout, count: MemoryLayout<AudioChannelLayout>.size)]
}

func pcmSettings(_ cut: Cut) -> [String: Any] {
    [AVFormatIDKey: kAudioFormatLinearPCM, AVLinearPCMBitDepthKey: 16, AVLinearPCMIsFloatKey: false,
     AVLinearPCMIsBigEndianKey: false, AVLinearPCMIsNonInterleaved: false,
     AVSampleRateKey: cut.music.sampleRateHz, AVNumberOfChannelsKey: cut.music.channels]
}

/// Draws one frame of the cut: black, the picture at its opacity, then the title and the card at theirs.
struct Painter {
    let cut: Cut
    let root: URL
    let title: CGImage
    let card: CGImage
    var heldPath: String? = nil
    var heldImage: CGImage? = nil

    mutating func picture(_ path: String) -> CGImage {
        if path != heldPath {  // the end card's fade reuses one picture for a second
            let image = loadImage(root.appendingPathComponent(path))
            guard [image.width, image.height] == cut.sizePx else {
                fail("\(path) is \(image.width)x\(image.height), not \(cut.sizePx[0])x\(cut.sizePx[1])")
            }
            heldPath = path
            heldImage = image
        }
        return heldImage!
    }

    mutating func draw(_ row: Row, pool: CVPixelBufferPool) -> CVPixelBuffer {
        var made: CVPixelBuffer?
        guard CVPixelBufferPoolCreatePixelBuffer(nil, pool, &made) == kCVReturnSuccess, let buffer = made else {
            fail("cannot make a pixel buffer")
        }
        let (width, height) = (cut.sizePx[0], cut.sizePx[1])
        CVPixelBufferLockBaseAddress(buffer, [])
        defer { CVPixelBufferUnlockBaseAddress(buffer, []) }
        guard let context = CGContext(data: CVPixelBufferGetBaseAddress(buffer), width: width, height: height,
                                      bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buffer),
                                      space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                      bitmapInfo: CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue)
        else { fail("cannot draw into a pixel buffer") }
        let all = CGRect(x: 0, y: 0, width: width, height: height)
        context.setFillColor(CGColor(gray: 0, alpha: 1))
        context.fill(all)
        if let path = row.picture, row.pictureAlpha > 0 {
            context.setAlpha(CGFloat(row.pictureAlpha))
            context.draw(picture(path), in: all)
        }
        for (layer, alpha) in [(title, row.titleAlpha), (card, row.cardAlpha)] where alpha > 0 {
            context.setAlpha(CGFloat(alpha))
            context.draw(layer, in: all)
        }
        return buffer
    }
}

/// Write every frame and the whole score, interleaved by time so neither input waits on the other.
func encode(_ options: Options, cut: Cut, output: URL) async -> Int {
    let (width, height) = options.size ?? (cut.sizePx[0], cut.sizePx[1])
    guard let writer = try? AVAssetWriter(outputURL: output, fileType: .mp4) else { fail("cannot write \(output.path)") }
    partialOutput = output
    let video = AVAssetWriterInput(mediaType: .video, outputSettings: videoSettings(options, cut: cut, width: width, height: height))
    let audio = AVAssetWriterInput(mediaType: .audio, outputSettings: audioSettings(cut))
    video.expectsMediaDataInRealTime = false
    audio.expectsMediaDataInRealTime = false
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: video, sourcePixelBufferAttributes: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA,
        kCVPixelBufferWidthKey as String: cut.sizePx[0], kCVPixelBufferHeightKey as String: cut.sizePx[1]])
    guard writer.canAdd(video), writer.canAdd(audio) else { fail("the writer refused the video or audio settings") }
    writer.add(video)
    writer.add(audio)

    let musicAsset = AVURLAsset(url: URL(fileURLWithPath: cut.music.file))
    guard let tracks = try? await musicAsset.loadTracks(withMediaType: .audio), tracks.count == 1,
          let musicReader = try? AVAssetReader(asset: musicAsset) else { fail("cannot read the music \(cut.music.file)") }
    let musicOutput = AVAssetReaderTrackOutput(track: tracks[0], outputSettings: pcmSettings(cut))
    musicReader.add(musicOutput)
    guard musicReader.startReading() else { fail("cannot read the music: \(musicReader.error?.localizedDescription ?? "unknown")") }

    guard writer.startWriting() else { fail("cannot start writing: \(writer.error?.localizedDescription ?? "unknown")") }
    writer.startSession(atSourceTime: .zero)
    var painter = Painter(cut: cut, root: URL(fileURLWithPath: cut.framesRoot, isDirectory: true),
                          title: textLayer(cut.title, width: cut.sizePx[0], height: cut.sizePx[1], lineGray: 1),
                          card: textLayer(cut.card, width: cut.sizePx[0], height: cut.sizePx[1], lineGray: 0.82))
    var next = 0
    var waitingSince: Date? = nil
    var sound = musicOutput.copyNextSampleBuffer()
    var audioSamples = 0
    if sound == nil { fail("the music has no samples") }
    while next < cut.frames.count || sound != nil {
        let videoTime = next < cut.frames.count ? Double(next) / Double(cut.fps) : .infinity
        let audioTime = sound.map { CMSampleBufferGetPresentationTimeStamp($0).seconds } ?? .infinity
        let videoFirst = videoTime <= audioTime
        if videoFirst || !audio.isReadyForMoreMediaData, next < cut.frames.count, video.isReadyForMoreMediaData {
            guard let pool = adaptor.pixelBufferPool else { fail("the writer has no pixel buffer pool: \(writer.error?.localizedDescription ?? "unknown")") }
            let appended = autoreleasepool {  // release each decoded picture before the next
                adaptor.append(painter.draw(cut.frames[next], pool: pool),
                               withPresentationTime: CMTime(value: CMTimeValue(next), timescale: CMTimeScale(cut.fps)))
            }
            guard appended else { fail("frame \(next) was not written: \(writer.error?.localizedDescription ?? "unknown")") }
            next += 1
            waitingSince = nil
            if next == cut.frames.count { video.markAsFinished() }
        } else if let buffer = sound, audio.isReadyForMoreMediaData {
            guard audio.append(buffer) else { fail("the music was not written: \(writer.error?.localizedDescription ?? "unknown")") }
            audioSamples += CMSampleBufferGetNumSamples(buffer)
            waitingSince = nil
            sound = musicOutput.copyNextSampleBuffer()
            if sound == nil { audio.markAsFinished() }
        } else {
            if writer.status != .writing { fail("writing stopped: \(writer.error?.localizedDescription ?? "unknown")") }
            let since = waitingSince ?? Date()
            waitingSince = since
            if Date().timeIntervalSince(since) > Limits.stallSeconds {
                fail("the writer took neither frames nor sound for \(Int(Limits.stallSeconds)) s at frame \(next)")
            }
            try? await Task.sleep(nanoseconds: 5_000_000)  // both inputs are busy encoding
        }
    }
    guard musicReader.status == .completed else { fail("reading the music stopped: \(musicReader.error?.localizedDescription ?? "unknown")") }
    await writer.finishWriting()
    guard writer.status == .completed else { fail("writing failed: \(writer.error?.localizedDescription ?? "unknown")") }
    return audioSamples
}

/// Mean and brightest luma (0-1) and the mean red, green and blue (0-255) of a BGRA picture.
func stats(_ buffer: CVPixelBuffer) -> (mean: Double, max: Double, rgb: [Double]) {
    CVPixelBufferLockBaseAddress(buffer, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(buffer, .readOnly) }
    let width = CVPixelBufferGetWidth(buffer), height = CVPixelBufferGetHeight(buffer)
    let row = CVPixelBufferGetBytesPerRow(buffer)
    let bytes = CVPixelBufferGetBaseAddress(buffer)!.assumingMemoryBound(to: UInt8.self)
    var total = 0.0, brightest = 0.0, blue = 0.0, green = 0.0, red = 0.0
    for y in 0..<height {
        for x in 0..<width {
            let p = bytes + y * row + x * 4  // B, G, R, A
            let value = (0.0722 * Double(p[0]) + 0.7152 * Double(p[1]) + 0.2126 * Double(p[2])) / 255
            total += value
            brightest = max(brightest, value)
            blue += Double(p[0]); green += Double(p[1]); red += Double(p[2])
        }
    }
    let count = Double(width * height)
    return (total / count, brightest, [red / count, green / count, blue / count])
}

func drawSheet(_ images: [(SheetEntry, CGImage)], cut: Cut, to url: URL) {
    let columns = min(cut.sheetColumns, images.count)
    let rows = (images.count + columns - 1) / columns
    let cellWidth = 480, cellHeight = 480 * images[0].1.height / images[0].1.width, gap = 6
    let width = columns * cellWidth + (columns + 1) * gap, height = rows * cellHeight + (rows + 1) * gap
    guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                  bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { fail("cannot draw the sheet") }
    context.setFillColor(gray: 0.12, alpha: 1)
    context.fill(CGRect(x: 0, y: 0, width: width, height: height))
    let labelFont = CTFontCreateWithName("Helvetica-Bold" as CFString, 16, nil)
    for (position, (entry, image)) in images.enumerated() {
        let x = gap + (position % columns) * (cellWidth + gap)
        let y = height - (position / columns + 1) * (cellHeight + gap)
        context.draw(image, in: CGRect(x: x, y: y, width: cellWidth, height: cellHeight))
        let caption = String(format: "%@  %.1f s", entry.label, Double(entry.frame) / Double(cut.fps))
        let line = CTLineCreateWithAttributedString(NSAttributedString(string: caption, attributes: [
            NSAttributedString.Key(kCTFontAttributeName as String): labelFont,
            NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 1, alpha: 1)]))
        context.setFillColor(gray: 0, alpha: 0.6)
        context.fill(CGRect(x: x, y: y, width: Int(CTLineGetTypographicBounds(line, nil, nil, nil)) + 16, height: 26))
        context.textPosition = CGPoint(x: x + 8, y: y + 8)
        CTLineDraw(line, context)
    }
    guard let sheet = context.makeImage(),
          let destination = CGImageDestinationCreateWithURL(url as CFURL, UTType.jpeg.identifier as CFString, 1, nil)
    else { fail("cannot write \(url.path)") }
    CGImageDestinationAddImage(destination, sheet, [kCGImageDestinationLossyCompressionQuality: 0.85] as CFDictionary)
    guard CGImageDestinationFinalize(destination) else { fail("cannot write \(url.path)") }
}

/// Decode every video frame: count, order, size; the colour of the probe and sheet frames; the end card's brightness;
/// the sheet.
func decodeVideo(_ options: Options, cut: Cut, asset: AVURLAsset) async throws -> [String: Any] {
    let tracks = try await asset.loadTracks(withMediaType: .video)
    guard tracks.count == 1 else { fail("the file has \(tracks.count) video tracks") }
    let size = try await tracks[0].load(.naturalSize)
    let range = try await tracks[0].load(.timeRange)
    let reader = try AVAssetReader(asset: asset)
    let output = AVAssetReaderTrackOutput(track: tracks[0], outputSettings: [
        kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
    reader.add(output)
    guard reader.startReading() else { fail("cannot read the video back: \(reader.error?.localizedDescription ?? "unknown")") }
    let wanted = Dictionary(cut.sheet.map { ($0.frame, $0) }, uniquingKeysWith: { first, _ in first })
    let cardFrame = cut.sheet.last?.frame ?? cut.frames.count - 1
    var labels: [Int: [String]] = [:]
    for entry in cut.probes + cut.sheet { labels[entry.frame, default: []].append(entry.label) }
    labels[cardFrame, default: []].append("end card text")
    let images = CIContext()
    var frames = 0, last = CMTime.negativeInfinity, ordered = true
    var sheet: [(SheetEntry, CGImage)] = []
    var probes: [[String: Any]] = []
    var firstMean = 1.0, cardMax = 0.0, blackMeans: [Int: Double] = [:]
    while let sample = output.copyNextSampleBuffer() {
        guard let buffer = CMSampleBufferGetImageBuffer(sample) else { continue }
        let time = CMSampleBufferGetPresentationTimeStamp(sample)
        if CMTimeCompare(time, last) <= 0 { ordered = false }
        last = time
        if let names = labels[frames] {
            let measured = stats(buffer)
            probes.append(["frame": frames, "label": names.joined(separator: "; "),
                           "mean_rgb": measured.rgb.map { ($0 * 10).rounded() / 10 },
                           "mean_luma": (measured.mean * 10000).rounded() / 10000,
                           "max_luma": (measured.max * 10000).rounded() / 10000])
            if frames == 0 { firstMean = measured.mean }
            if frames == cardFrame { cardMax = measured.max }
            let row = cut.frames[min(frames, cut.frames.count - 1)]
            if (row.picture == nil || row.pictureAlpha == 0), row.titleAlpha == 0, row.cardAlpha == 0 {
                blackMeans[frames] = measured.mean
            }
        }
        if options.sheet != nil, let entry = wanted[frames] {
            let picture = CIImage(cvPixelBuffer: buffer)
            if let image = images.createCGImage(picture, from: picture.extent) { sheet.append((entry, image)) }
        }
        frames += 1
    }
    guard reader.status == .completed else { fail("decoding the video stopped: \(reader.error?.localizedDescription ?? "unknown")") }
    if let path = options.sheet, !sheet.isEmpty { drawSheet(sheet, cut: cut, to: URL(fileURLWithPath: path)) }
    return ["decoded_frames": frames, "timestamps_increasing": ordered, "size_px": [Int(size.width), Int(size.height)],
            "video_duration_s": (range.duration.seconds * 1000).rounded() / 1000,
            "first_frame_mean_luma": (firstMean * 10000).rounded() / 10000,
            "card_frame": cardFrame, "card_frame_max_luma": (cardMax * 10000).rounded() / 10000,
            "black_frames": blackMeans.keys.sorted(),
            "black_frames_max_mean_luma": ((blackMeans.values.max() ?? 1) * 10000).rounded() / 10000,
            "probes": probes, "sheet_frames": sheet.map { $0.0.frame }]
}

/// Decode the whole audio track: channels, rate, length and peak.
func decodeAudio(cut: Cut, asset: AVURLAsset) async throws -> [String: Any] {
    let tracks = try await asset.loadTracks(withMediaType: .audio)
    guard tracks.count == 1 else { fail("the file has \(tracks.count) audio tracks") }
    let descriptions = try await tracks[0].load(.formatDescriptions)
    guard let description = descriptions.first,
          let basic = CMAudioFormatDescriptionGetStreamBasicDescription(description)?.pointee else {
        fail("the audio track has no format")
    }
    let reader = try AVAssetReader(asset: asset)
    let output = AVAssetReaderTrackOutput(track: tracks[0], outputSettings: pcmSettings(cut))
    reader.add(output)
    guard reader.startReading() else { fail("cannot read the audio back: \(reader.error?.localizedDescription ?? "unknown")") }
    var samples = 0, peak: Int32 = 0
    while let sample = output.copyNextSampleBuffer() {
        samples += CMSampleBufferGetNumSamples(sample)
        guard let block = CMSampleBufferGetDataBuffer(sample) else { continue }
        let length = CMBlockBufferGetDataLength(block)
        var data = [Int16](repeating: 0, count: length / 2)
        let copied = data.withUnsafeMutableBytes { CMBlockBufferCopyDataBytes(block, atOffset: 0, dataLength: length, destination: $0.baseAddress!) }
        guard copied == kCMBlockBufferNoErr else { fail("cannot read the decoded audio") }
        for value in data { peak = max(peak, abs(Int32(value))) }
    }
    guard reader.status == .completed else { fail("decoding the audio stopped: \(reader.error?.localizedDescription ?? "unknown")") }
    let seconds = Double(samples) / Double(cut.music.sampleRateHz)
    let peakDbfs = peak > 0 ? 20 * log10(Double(peak) / 32768) : -200
    return ["audio_format": basic.mFormatID == kAudioFormatMPEG4AAC ? "AAC" : String(basic.mFormatID),
            "audio_channels": Int(basic.mChannelsPerFrame), "audio_sample_rate_hz": Int(basic.mSampleRate),
            "audio_decoded_s": (seconds * 1000).rounded() / 1000, "audio_peak_dbfs": (peakDbfs * 10).rounded() / 10]
}

func checks(_ report: [String: Any], cut: Cut, size: (Int, Int)) -> [[String: Any]] {
    let seconds = Double(cut.frames.count) / Double(cut.fps)
    func row(_ name: String, _ ok: Bool, _ expected: Any, _ actual: Any?) -> [String: Any] {
        ["name": name, "status": ok ? "passed" : "failed", "expected": expected, "actual": actual ?? NSNull()]
    }
    let decoded = report["decoded_frames"] as? Int, videoS = report["video_duration_s"] as? Double ?? -1
    let audioS = report["audio_decoded_s"] as? Double ?? -1, peak = report["audio_peak_dbfs"] as? Double ?? -200
    return [
        row("every video frame decodes", decoded == cut.frames.count, cut.frames.count, decoded),
        row("timestamps increase", report["timestamps_increasing"] as? Bool == true, true, report["timestamps_increasing"]),
        row("picture size", report["size_px"] as? [Int] == [size.0, size.1], [size.0, size.1], report["size_px"]),
        row("video length", abs(videoS - seconds) < 0.5 / Double(cut.fps), seconds, videoS),
        row("audio is AAC", report["audio_format"] as? String == "AAC", "AAC", report["audio_format"]),
        row("audio channels and rate", report["audio_channels"] as? Int == cut.music.channels
            && report["audio_sample_rate_hz"] as? Int == cut.music.sampleRateHz,
            [cut.music.channels, cut.music.sampleRateHz], [report["audio_channels"], report["audio_sample_rate_hz"]]),
        row("audio length", abs(audioS - cut.expected.audioS) <= Limits.audioToleranceS, cut.expected.audioS, audioS),
        row("audio is heard", peak > Limits.audibleDbfs, "> \(Limits.audibleDbfs) dBFS", peak),
        row("frames meant to be black are black (the first and the last)",
            (report["black_frames"] as? [Int])?.contains(0) == true
            && (report["black_frames"] as? [Int])?.contains(cut.frames.count - 1) == true
            && (report["black_frames_max_mean_luma"] as? Double ?? 1) < Limits.blackFrameMean,
            "frames 0 and \(cut.frames.count - 1) below \(Limits.blackFrameMean)",
            ["frames": report["black_frames"] ?? NSNull(), "max_mean_luma": report["black_frames_max_mean_luma"] ?? NSNull()]),
        row("end card shows its text", (report["card_frame_max_luma"] as? Double ?? 0) > Limits.cardTextMax,
            "> \(Limits.cardTextMax)", report["card_frame_max_luma"]),
    ]
}

let options = parse(CommandLine.arguments)
let output = URL(fileURLWithPath: options.out)
for path in [options.out, options.sheet, options.report].compactMap({ $0 }) where FileManager.default.fileExists(atPath: path) {
    fail("\(path) exists; choose another name (nothing is replaced)")
}
let cut = loadCut(options.cut)
let started = Date()
let audioSamplesIn = await encode(options, cut: cut, output: output)
let size = options.size ?? (cut.sizePx[0], cut.sizePx[1])
var report: [String: Any] = [
    "cut": options.cut, "file": output.path, "frames_in": cut.frames.count, "fps": cut.fps, "source_px": cut.sizePx,
    "codec": "H.264 High, BT.709", "audio_bitrate_bps": cut.audioBitrateBps, "music": cut.music.file,
    "video_bitrate_bps": options.bitrate > 0 ? options.bitrate : cut.videoBitrateBps,
    "audio_samples_in": audioSamplesIn, "encode_seconds": Int(Date().timeIntervalSince(started))]
do {
    let asset = AVURLAsset(url: output)
    report.merge(try await decodeVideo(options, cut: cut, asset: asset)) { _, new in new }
    report.merge(try await decodeAudio(cut: cut, asset: asset)) { _, new in new }
} catch {
    fail("cannot read the file back: \(error.localizedDescription)")
}
report["bytes"] = (try? FileManager.default.attributesOfItem(atPath: output.path)[.size] as? Int) ?? 0
report["expected"] = ["frames": cut.frames.count, "size_px": [size.0, size.1],
                      "duration_s": Double(cut.frames.count) / Double(cut.fps), "audio_s": cut.expected.audioS]
let results = checks(report, cut: cut, size: size)
let ok = results.allSatisfy { $0["status"] as? String == "passed" }
report["checks"] = results
report["status"] = ok ? "passed" : "failed"
if let sheet = options.sheet { report["sheet"] = sheet }
let json = try! JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
if let path = options.report { try! json.write(to: URL(fileURLWithPath: path)) }
FileHandle.standardOutput.write(json + "\n".data(using: .utf8)!)
if ok { partialOutput = nil } else { fail("the file did not decode as expected (report above); it was removed", status: 2) }
exit(0)

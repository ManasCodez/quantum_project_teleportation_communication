import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let arguments = CommandLine.arguments
let url = URL(fileURLWithPath: arguments[1])
guard let document = CGPDFDocument(url as CFURL) else { fatalError("Cannot open PDF") }
let folder = arguments[2]
try FileManager.default.createDirectory(atPath: folder, withIntermediateDirectories: true)
for i in 1...document.numberOfPages {
    guard let page = document.page(at: i) else { continue }
    let box = page.getBoxRect(.mediaBox)
    let scale = 1.25
    let w = Int(box.width*scale), h = Int(box.height*scale)
    let context = CGContext(data:nil, width:w, height:h, bitsPerComponent:8, bytesPerRow:0,
        space:CGColorSpaceCreateDeviceRGB(), bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
    context.setFillColor(CGColor(gray:1, alpha:1)); context.fill(CGRect(x:0,y:0,width:w,height:h))
    context.scaleBy(x:scale,y:scale); context.drawPDFPage(page)
    let image=context.makeImage()!
    let path=URL(fileURLWithPath: folder).appendingPathComponent(String(format:"page-%02d.png",i))
    let destination=CGImageDestinationCreateWithURL(path as CFURL, UTType.png.identifier as CFString,1,nil)!
    CGImageDestinationAddImage(destination,image,nil)
    CGImageDestinationFinalize(destination)
}
print("Rendered \(document.numberOfPages) pages")

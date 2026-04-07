from PIL import Image, ImageDraw, ImageFont
import os

def coupons(names: list, certificate: str, font_path: str, qr_folder: str, name2: list):
    # Create a folder named "certificates" if it doesn't exist
    output_folder = "certificates2"
    os.makedirs(output_folder, exist_ok=True)

    for name, name2_entry in zip(names, name2):
        text_y_position = 610
        text_x_position = 850
        img = Image.open(certificate, mode='r')
        image_width = img.width
        image_height = img.height
        draw = ImageDraw.Draw(img)
        font = ImageFont.truetype(font_path, 120)
        text_width = draw.textlength(name2_entry, font=font)
        text_height = draw.textlength(name2_entry, font=font)
        text_color = (255, 189, 51)

        draw.text(
            (text_x_position, text_y_position),
            name2_entry,
            font=font,
            fill=text_color
        )
        font2 = ImageFont.truetype(font_path, 50)
        draw.text(
            (850, 1350),
            "VERIFY",
            font=font2,
            fill=text_color
        )

        # Specify the full path to the QR code image
        qr_code_path = os.path.join(qr_folder, f"{name}.png")

        # Load QR code image and paste it onto the certificate
        qr_img = Image.open(qr_code_path)
        img.paste(qr_img, (810, 1070))  # You can adjust the position as needed

        # Save the certificate in the "certificates" folder
        certificate_path = os.path.join(output_folder, f"{name}_certificate.png")
        img.save(certificate_path)

# Driver Code
if __name__ == "__main__":
    NAME2 = ['AYUSH KUMAR']
    NAMES=['22BCE10388']
    # Use the full path to your font file or choose a system font
    FONT = r"C:\Windows\Fonts\Georgia.ttf"  # Replace with the name of a system font or provide the full path to your font file

    # Specify the full path to your certificate PNG file
    CERTIFICATE = r"C:\Users\ayush\Downloads\Cream Green Professional Appreciation Certificate (1).png"

    # Specify the folder where QR code images are located
    QR_FOLDER = r"C:\Users\ayush\PycharmProjects\codevita\Python Programming B21\qr_codes"

    coupons(NAMES, CERTIFICATE, FONT, QR_FOLDER, NAME2)
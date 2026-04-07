from PIL import Image
import os

def overlay_qr_on_images(qr_folder, images_folder, output_folder):
    # Ensure output folder exists
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Loop through the QR code files
    for qr_file in os.listdir(qr_folder):
        if qr_file.endswith(".png"):
            reg_number = os.path.splitext(qr_file)[0]  # Extract registration number from the file name

            # Path to the corresponding image in the images folder
            image_path = os.path.join(images_folder, f"{reg_number}.png")
            qr_code_path = os.path.join(qr_folder, qr_file)

            if os.path.exists(image_path):
                # Open the QR code and the corresponding image
                qr_code = Image.open(qr_code_path)
                image = Image.open(image_path)

                # Optionally resize QR code if needed (e.g., to 100x100 pixels)
                qr_code = qr_code.resize((200, 200))

                # Get the position to paste the QR code (bottom-right corner of the image)
                image_width, image_height = image.size
                qr_width, qr_height = qr_code.size
                position = (image_width - qr_width - 300, image_height - qr_height - 50)  # Adjust the padding as needed

                # Paste the QR code onto the image
                image.paste(qr_code, position, qr_code if qr_code.mode == 'RGBA' else None)

                # Save the new image with the QR code
                output_image_path = os.path.join(output_folder, f"{reg_number}_with_qr.png")
                image.save(output_image_path)

                print(f"Overlayed QR code on {reg_number}.png and saved as {reg_number}.png")
            else:
                print(f"Image for registration number {reg_number} not found in {images_folder}.")

if __name__ == "__main__":
    qr_folder = "./qr_codes"  # Folder containing QR code images
    images_folder = "./images/Event"  # Folder containing PNG images with registration numbers as filenames
    output_folder = "./output_images"  # Folder to save the output images with QR codes

    overlay_qr_on_images(qr_folder, images_folder, output_folder)
    print("QR codes overlayed on images successfully.")

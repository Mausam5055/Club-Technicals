import pdf417gen
from PIL import Image
from datetime import datetime
from urllib.parse import urlparse

class URLBarcodeGenerator:
    def is_valid_url(self, url):
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    def generate_barcode(self, url, filename=None):
        if not self.is_valid_url(url):
            raise ValueError("Please enter a valid URL (e.g., https://example.com)")

        # If no filename provided, create one with timestamp
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"pdf417_{timestamp}.png"
        elif not filename.lower().endswith('.png'):
            filename = f"{filename}.png"

        # Generate PDF417 barcode
        codes = pdf417gen.encode(url, columns=6, security_level=2)
        image = pdf417gen.render_image(codes, scale=2, ratio=3, padding=0, bg_color='white', fg_color='black')

        # Resize to requested dimensions (width=260, height=76)
        image = image.resize((260, 76), Image.LANCZOS)
        image.save(filename)
        return filename

def main():
    generator = URLBarcodeGenerator()
    
    while True:
        print("\nURL Barcode Generator")
        print("1. Generate Barcode")
        print("2. Exit")
        
        choice = input("Enter your choice (1-2): ")
        
        if choice == "1":
            try:
                url = input("Enter the URL to encode: ")
                filename = input("Enter filename without extension (press Enter for automatic naming): ")
                
                saved_file = generator.generate_barcode(url, filename if filename else None)
                print(f"Barcode saved as: {saved_file}")
                print("This barcode can be scanned with any standard barcode scanner")
                
            except ValueError as e:
                print(f"Error: {str(e)}")
            except Exception as e:
                print(f"An error occurred: {str(e)}")
            
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()


print("Attempting to import required libraries...")
try:
    import cv2
    print("Successfully imported 'cv2'")
    import face_recognition
    print("Successfully imported 'face_recognition'")
    print("\nAll libraries are installed correctly!")
except ImportError as e:
    print(f"\n--- IMPORT ERROR ---")
    print(f"A required library is missing: {e}")
    print("\nPlease activate your virtual environment and run the installation command again:")
    print('pip install -r "c:\\Users\\nauti\\OneDrive\\Documents\\code\\New folder\\requirements.txt"')
except Exception as e:
    print(f"\nAn unexpected error occurred: {e}")
    input("\nPress Enter to exit...")
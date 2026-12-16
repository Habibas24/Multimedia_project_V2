
from pathlib import Path
import tempfile

from ai.image.image_service import predict_food

PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGE_DIR = PROJECT_ROOT / "uploads" / "images"

# الصور المطلوبة للاختبار
TEST_IMAGES = [
    "pizza.jpg",
    "burger.jpg",
    "chicken.jpg",
    "fries.jpg",
    "salad.jpg",
    "pizza.png",
]


def test_valid_images():
    print("\n========== VALID IMAGE TESTS ==========")

    for image_name in TEST_IMAGES:
        image_path = IMAGE_DIR / image_name

        if not image_path.exists():
            print(f"[SKIPPED] {image_name} - Image not found")
            continue

        try:
            result = predict_food(str(image_path))

            assert "name" in result
            assert "confidence" in result
            assert "alternatives" in result

            assert 0 <= result["confidence"] <= 1

            print(f"\n[PASSED] {image_name}")
            print("Prediction:", result["name"])
            print("Confidence:", result["confidence"])
            print("Alternatives:", result["alternatives"])

        except Exception as error:
            print(f"\n[FAILED] {image_name}")
            print("Error:", error)


def test_missing_image():
    print("\n========== MISSING IMAGE TEST ==========")

    missing_path = IMAGE_DIR / "not_found.jpg"

    try:
        predict_food(str(missing_path))
        print("[FAILED] Expected FileNotFoundError")

    except FileNotFoundError:
        print("[PASSED] Missing image handled correctly")

    except Exception as error:
        print("[FAILED]", error)


def test_unsupported_format():
    print("\n========== UNSUPPORTED FORMAT TEST ==========")

    with tempfile.NamedTemporaryFile(suffix=".pdf") as temp:
        try:
            predict_food(temp.name)
            print("[FAILED] Expected ValueError")

        except ValueError:
            print("[PASSED] Unsupported format handled correctly")

        except Exception as error:
            print("[FAILED]", error)


if __name__ == "__main__":
    test_valid_images()
    test_missing_image()
    test_unsupported_format()

    print("\n========== TESTING FINISHED ==========")

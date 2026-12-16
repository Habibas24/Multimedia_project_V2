import sys
from ai.image.image_service import predict_food

if __name__ == "__main__":
    print(predict_food(sys.argv[1]))
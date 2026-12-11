"""Download PlantVillage through TensorFlow Datasets and export class folders."""
import argparse, glob, sys
from pathlib import Path
from PIL import Image
import tensorflow as tf
import tensorflow_datasets as tfds

if sys.platform == "win32":  # tf.io.gfile.glob ignores [..] patterns on Windows, so the TFDS builder would find no images.
    tf.io.gfile.glob = lambda pattern: glob.glob(str(pattern))

# TFDS labels maize as "Corn___*"; class_config.json uses the original PlantVillage "Corn_(maize)___*" folder names.
FOLDER_NAMES = {
    "Corn___Cercospora_leaf_spot Gray_leaf_spot": "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn___Common_rust": "Corn_(maize)___Common_rust_",
    "Corn___Northern_Leaf_Blight": "Corn_(maize)___Northern_Leaf_Blight",
    "Corn___healthy": "Corn_(maize)___healthy",
}

parser = argparse.ArgumentParser()
parser.add_argument("--data-dir", default="ml/data/tfds")
parser.add_argument("--output-dir", default="ml/data/plant_village")
args = parser.parse_args()
dataset, info = tfds.load("plant_village", data_dir=args.data_dir, download=True, split="train", as_supervised=True, with_info=True)
output = Path(args.output_dir)
for index, (image, label) in enumerate(tfds.as_numpy(dataset)):
    class_name = info.features["label"].int2str(int(label))
    class_name = FOLDER_NAMES.get(class_name, class_name)
    destination = output / class_name / f"{index:06d}.jpg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(destination, format="JPEG", quality=95)
print(f"Exported {index + 1} images to {output}.")

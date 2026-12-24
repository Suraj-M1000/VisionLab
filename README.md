# 🔬 VisionLab — Computer Vision Playground

> **See the world through the lens of Computer Vision.** 👁️

VisionLab is a Python-based Computer Vision application that brings together five different computer vision projects under one unified desktop interface.

Built using **OpenCV, TensorFlow, Keras, and PySide6**, VisionLab combines traditional computer vision techniques with deep learning models to perform real-time detection, image classification, and prediction.

Whether it's detecting faces, identifying colors, tracking movement, predicting age and gender, or distinguishing between cats and dogs — VisionLab brings these capabilities together in one place! 🚀

---

## ✨ Features

VisionLab currently includes five computer vision modules:

### 1. 🧑 Age & Gender Detection

- Detects faces using OpenCV Haar Cascade.
- Predicts the estimated age and gender using a trained CNN model.
- Uses an enlarged face region to provide more facial context to the prediction model.
- Performs predictions when the user requests a capture.

### 2. 🐶 Cat & Dog Classification

- Classifies images into two categories: Cat or Dog.
- Uses a CNN model built around the VGG16 architecture.
- Supports image-based classification through the application.

### 3. 👁️ Face & Eye Detection

- Detects human faces in real time.
- Identifies eyes within detected facial regions.
- Uses OpenCV Haar Cascade classifiers.

### 4. 🎨 Color Detection

- Detects and identifies colors in images or live camera frames.
- Uses OpenCV image processing techniques.
- Displays color information based on the selected or detected region.

### 5. 🏃 Movement Detection

- Detects movement in a live camera feed.
- Uses frame processing and background/motion analysis.
- Highlights detected movement in the video stream.

---

## 🖥️ Application Overview

VisionLab provides a unified desktop interface built with PySide6.

Each feature has its own dedicated page, allowing users to switch between different computer vision applications without launching separate programs.

The application also uses centralized camera management to coordinate webcam access between its features.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Image processing and object detection |
| TensorFlow | Deep learning framework |
| Keras | CNN model development and inference |
| VGG16 | Transfer learning for Cat & Dog classification |
| PySide6 | Desktop GUI development |
| NumPy | Numerical operations |
| Pandas | Data handling |
| Scikit-learn | Machine learning utilities |
| Matplotlib | Data visualization |
| Pillow | Image processing |

---

## 📂 Project Structure

```text
VisionLab/
│
├── app/                         # PySide6 GUI application
│   ├── dashboard.py
│   ├── main_window.py
│   ├── camera_page.py
│   ├── age_gender_page.py
│   ├── cat_dog_page.py
│   ├── face_eye_page.py
│   ├── color_page.py
│   ├── movement_page.py
│   ├── catalog.py
│   ├── feature_page.py
│   └── styles.py
│
├── core/                        # Shared application components
│   └── camera.py
|
├── docs/
│   └── screenshots/
│       ├── age-gender-detection.webp
│       ├── cat-dog-classification.webp
│       ├── color-detection.webp
│       ├── face-eye-detection.webp
│       └── movement-detection.webp
│
├── features/
│   │
│   ├── Age_Gender/
│   │   ├── data/
│   │   ├── models/
│   │   │   └── best_age_gender_model.keras
│   │   ├── notebooks/
│   │   └── src/
│   │       └── predictor.py
│   │
│   ├── Cat_Dog/
│   │   ├── data/
│   │   ├── models/
│   │   │   └── Best_CNN_by_VGG16.keras
│   │   ├── notebooks/
│   │   └── src/
│   │       └── predictor.py
│   │
│   ├── Color_Detection/
│   │   ├── color_detection.py
│   │   └── src/
│   │       └── detector.py
│   │
│   ├── Face_Eye_Detection/
│   │   ├── data/
│   │   │   ├── haarcascade_eye.xml
│   │   │   └── haarcascade_frontalface_default.xml
│   │   └── src/
│   │       └── detector.py
│   │
│   └── Movement_Detection/
│       ├── movement_Detection.py
│       └── src/
│           └── detector.py
│
├── Age_&_Gender_Test.py
├── Dog_&_Cat_Test.py
├── FaceNEye_Detect_Test.py
├── Color_Detection_Test.py
├── Movement_Detection_Test.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Note: Dataset files and temporary development files are not all shown in this overview.*

---

## ⚙️ Installation & Setup

Follow these steps to run VisionLab on your local machine.

### 1. Clone the repository

```bash
git clone https://github.com/Suraj-M1000/VisionLab.git
```

Navigate into the project directory:

```bash
cd VisionLab
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Launch VisionLab

```bash
python main.py
```

🎉 That's it! The VisionLab desktop application should now launch.

---

## 🧪 Running Individual Features

Apart from the unified GUI, each computer vision project also has its own standalone test script.

These scripts allow you to explore and test individual features independently.

Run them from the project's root directory:

| Feature | Command |
|---|---|
| Age & Gender Detection | `python "Age_&_Gender_Test.py"` |
| Cat & Dog Classification | `python "Dog_&_Cat_Test.py"` |
| Face & Eye Detection | `python FaceNEye_Detect_Test.py` |
| Color Detection | `python Color_Detection_Test.py` |
| Movement Detection | `python Movement_Detection_Test.py` |

---

## 📸 Application Showcase

Take a look at VisionLab in action! Each feature has its own dedicated interface, designed to make computer vision experimentation simple and interactive.

### 🧑 Age & Gender Detection

Estimate age and predict gender using a trained multi-output CNN model.

![Age and Gender Detection](docs/screenshots/age-gender-detection.webp)

### 🐶 Cat & Dog Classification

Classify images of cats and dogs using a CNN model based on VGG16.

![Cat and Dog Classification](docs/screenshots/dog-cat-classification.webp)

### 🎨 Color Detection

Identify selected colors and highlight matching regions using HSV color segmentation.

![Color Detection](docs/screenshots/color-detection.webp)

### 👁️ Face & Eye Detection

Detect faces and eyes in a live camera feed using Haar Cascade classifiers.

![Face and Eye Detection](docs/screenshots/face-eye-detection.webp)

### 🏃 Movement Detection

Identify movement between consecutive camera frames using frame differencing.

![Movement Detection](docs/screenshots/movement-detection.webp)


---

## 📚 Datasets

The deep learning models in VisionLab were developed using publicly available datasets from Kaggle.

### 🧑 UTKFace — Age & Gender Detection

**Dataset:** [UTKFace New – Kaggle](https://www.kaggle.com/datasets/jangedoo/utkface-new)

Used for training the Age & Gender prediction model.

### 🐱 Dog and Cat Classification Dataset

**Dataset:** [Dog and Cat Classification Dataset – Kaggle](https://www.kaggle.com/datasets/bhavikjikadara/dog-and-cat-classification-dataset)

Used for developing the Cat & Dog classification model based on VGG16.

### 📥 Dataset Setup

1. Visit the respective Kaggle dataset links.
2. Download the datasets.
3. Extract the files locally.
4. Place the datasets in the appropriate feature data directories, following the paths expected by the training notebooks or scripts.

**Important:** The original UTKFace training dataset is not included in this GitHub repository because of its size. Users must download it separately from Kaggle if they want to reproduce the training process.

---

## 🧠 Pretrained Models

VisionLab includes the trained models required for its deep learning features.

| Model | Purpose |
|---|---|
| `best_age_gender_model.keras` | Age & Gender prediction |
| `Best_CNN_by_VGG16.keras` | Cat & Dog classification |

The trained model files are included in the repository, so users do not need to train the models again just to run the corresponding prediction features.

The Jupyter notebooks are also included for exploring the model development and experimentation process.

---

## 📋 Requirements

VisionLab uses the following main dependencies:

```text
tensorflow==2.22.0
keras==3.16.0
numpy==2.5.5
pandas==3.1.2
scikit-learn==1.10.0
matplotlib==3.11.2
Pillow==13.0.0
PySide6==6.8.3
opencv-python==4.13.0
```

For a complete dependency installation, use the provided `requirements.txt`.

---

## ⚠️ Important Notes

- A working webcam is required for live camera-based features.
- The trained `.keras` model files must remain in their expected model directories.
- OpenCV must be installed correctly so its bundled Haar Cascade classifiers are available.
- The original UTKFace dataset is excluded from the repository.
- Ensure that your Python environment has all required dependencies installed.

---

## 🌱 Future Improvements

VisionLab is an evolving project, and there is always room to explore more possibilities.

Some potential improvements include:

- Adding more object detection models.
- Improving prediction accuracy and performance.
- Adding more interactive computer vision features.
- Enhancing the GUI and user experience.
- Exploring real-time deep learning applications.

---

## AI-Assisted Development

VisionLab was developed primarily as a hands-on learning and portfolio project focused on Computer Vision, Deep Learning, and CNN-based applications.

The core computer vision algorithms, model development, training, and initial feature implementations were developed by me as part of my learning journey.

OpenAI's ChatGPT was used as an AI-assisted development collaborator for:

- Desktop GUI design and PySide6 implementation.
- Project architecture and code organization.
- Refactoring standalone implementations into reusable modules.
- Feature integration, debugging, and documentation assistance.

This project demonstrates both practical Computer Vision and Deep Learning skills and the effective use of modern AI-assisted software development tools.

---

## 🙌 Acknowledgements

A special thanks to the creators and contributors of the open-source tools, frameworks, and datasets that made this project possible.

- [OpenCV](https://opencv.org/)
- [TensorFlow](https://www.tensorflow.org/)
- [Keras](https://keras.io/)
- [PySide6](https://doc.qt.io/qtforpython-6/)
- [Kaggle](https://www.kaggle.com/)

---

<p align="center">

**Made with ❤️, Python, and a passion for Computer Vision.**

### 🔬 Welcome to VisionLab!

</p>

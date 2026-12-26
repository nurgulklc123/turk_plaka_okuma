from pathlib import Path

from ultralytics import YOLO

VERI = Path("data/yolo").resolve()

# Modele fotoğrafların nerede olduğunu söyleyen dosya
(VERI / "data.yaml").write_text(f"""path: {VERI}
train: images/train
val: images/val
test: images/test
names:
  0: plaka
""")

model = YOLO("yolo11n.pt")      # hazır model

model.train(
    data=str(VERI / "data.yaml"),
    epochs=30,                  # 30 tur
    patience=10,                # 10 tur iyileşmezse dur
    imgsz=640,
    batch=16,
    device="mps",               # Mac'in grafik işlemcisi
    fliplr=0.0,                 # aynalama yok, yazı ters olmasın
    deterministic=False,
    seed=42,
    project=str(Path("runs").resolve()),
    name="plaka",
    exist_ok=True,
)
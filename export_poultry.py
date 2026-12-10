import torch
from transformers import MobileNetV2ForImageClassification

MODEL = "mosiAfrica/poultry-disease-mobilenetv2"
model = MobileNetV2ForImageClassification.from_pretrained(MODEL).eval()
dummy = torch.randn(1, 3, 224, 224)
torch.onnx.export(
    model,
    dummy,
    "poultry_disease_mobilenetv2.onnx",
    input_names=["pixel_values"],
    output_names=["logits"],
    dynamic_axes={"pixel_values": {0: "batch"}, "logits": {0: "batch"}},
    opset_version=17,
    do_constant_folding=True,
    dynamo=False,
)
print("exported", model.config.id2label)

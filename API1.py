import os

# 获取当前脚本所在的绝对路径
script_dir = os.path.dirname(os.path.abspath(__file__))

# 将当前工作目录更改为脚本所在的文件夹
os.chdir(script_dir)

# 现在当前工作目录已经是脚本所在的文件夹
print(os.getcwd())


from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
from transformers import BertTokenizer
import torch.nn as nn
from transformers import BertModel

# 定义 CompositeBERT 模型
class CompositeBERT(nn.Module):
    def __init__(self, bert_model_name="bert-base-uncased", num_classes=2):
        super().__init__()
        self.bert = BertModel.from_pretrained(bert_model_name)
        self.conv1d = nn.Conv1d(768, 256, kernel_size=3, padding=1)
        self.attention = nn.MultiheadAttention(embed_dim=256, num_heads=4)
        self.classifier = nn.Sequential(
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes)
        )

    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        sequence_output = outputs.last_hidden_state
        cnn_input = sequence_output.permute(0, 2, 1)
        cnn_output = self.conv1d(cnn_input)
        cnn_output = cnn_output.permute(0, 2, 1)
        attn_output, _ = self.attention(
            cnn_output.permute(1, 0, 2),
            cnn_output.permute(1, 0, 2),
            cnn_output.permute(1, 0, 2)
        )
        attn_output = attn_output.permute(1, 0, 2)
        pooled_output = torch.mean(attn_output, dim=1)
        logits = self.classifier(pooled_output)
        return logits

app = Flask(__name__)
CORS(app)

# 初始化模型
loaded_model = CompositeBERT()
loaded_model.load_state_dict(torch.load('composite_bert_fraud1.pth'))
loaded_model.eval()

# 加载分词器
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json(force=True)
    text = data.get('text')
    if not text:
        return jsonify({'error': 'Missing text field'}), 400

    encoding = tokenizer.encode_plus(
        text,
        max_length=128,
        padding="max_length",
        truncation=True,
        return_tensors="pt"
    )
    input_ids = encoding["input_ids"]
    attention_mask = encoding["attention_mask"]

    with torch.no_grad():
        output = loaded_model(input_ids, attention_mask)
        prob = torch.softmax(output, dim=1)[0].cpu().numpy()
        prediction = "诈骗" if prob[1] > prob[0] else "非诈骗"

    return jsonify({'prediction': prediction})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)  # 关闭自动重载
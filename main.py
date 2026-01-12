import sounddevice as sd
import queue
import json
from vosk import Model, KaldiRecognizer
from opencc import OpenCC
# ========================
# === 基本參數設定區 ===
# ========================
DEVICE_NAME = "ReSpeaker 4 Mic Array"
CHANNEL_INDEX = 0
SAMPLE_RATE = 16000
MODEL_PATH = "vosk-model-small-cn-0.22"
DEVICE_INDEX = 2
HOTWORD_FILE = "hotword.txt"
# ========================
# === 準備裝置與模型 ===
# ========================
q_audio = queue.Queue()
model = Model(MODEL_PATH)
recognizer = KaldiRecognizer(model, SAMPLE_RATE)
cc = OpenCC('s2t')  # s2t：簡體轉繁體
# ========================
# 載入 hotword 關鍵詞
# ========================
with open(HOTWORD_FILE, 'r', encoding='utf-8') as f:
    hotwords = [line.strip() for line in f if line.strip()]

print(f"🔥 熱詞列表：{hotwords}")

# ========================
# === 音訊回呼處理 ===
# ========================
def audio_callback(indata, frames, time, status):
    if status:
        print("音訊錯誤:", status)
    q_audio.put(bytes(indata))

# ========================
# === 開始錄音與辨識 ===
# ========================
try:
    with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000, dtype='int16',
                           channels=1, device=DEVICE_INDEX, callback=audio_callback):
        print("開始中文語音辨識（按 Ctrl+C 停止）...")
        while True:
            data = q_audio.get()
            if recognizer.AcceptWaveform(data):
                result = recognizer.Result()
                text = json.loads(result).get('text', '')
                if text:
                    text = cc.convert(text)
                    print("🎤 辨識文字：", text)
                    for word in hotwords:
                        if word in text:
                            print(f"✅ 偵測到關鍵字：{word}")
                #if text.strip():
                #    print("辨識結果：", text)
except KeyboardInterrupt:
    print("\n🛑 收到 Ctrl+C，結束程式。")
except Exception as e:
    print(f"發生例外錯誤：{e}")


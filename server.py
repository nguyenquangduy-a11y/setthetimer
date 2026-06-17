from flask import Flask, request, jsonify
import re

app = Flask(__name__)

# This dictionary maps spoken text numbers to integers
WORD_TO_NUM = {
    'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
    'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
    'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50
}

@app.route('/get_time', methods=['POST'])
def get_time():
    data = request.json
    text = data.get('text', '').lower()
    print(f"Server processing text: '{text}'") 
    
    total_seconds = 0
    
    # 1. Match numeric digits (e.g., "3 seconds", "10 minutes")
    min_digit = re.search(r'(\d+)\s*(min|minute)', text)
    sec_digit = re.search(r'(\d+)\s*(sec|second)', text)
    
    if min_digit:
        total_seconds += int(min_digit.group(1)) * 60
    if sec_digit:
        total_seconds += int(sec_digit.group(1))
        
    # 2. Match spoken text words (e.g., "three seconds", "ten minutes")
    for word, value in WORD_TO_NUM.items():
        if re.search(rf'{word}\s*(min|minute)', text):
            total_seconds += value * 60
        if re.search(rf'{word}\s*(sec|second)', text):
            total_seconds += value

    print(f"Calculated seconds: {total_seconds}") 
    return jsonify({'seconds': total_seconds})

if __name__ == '__main__':
    app.run(port=5000)
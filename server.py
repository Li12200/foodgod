from flask import Flask, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

DATA_FILE = 'data/food_data.json'
os.makedirs('data', exist_ok=True)

def load_data():
    if not os.path.exists(DATA_FILE):
        default_data = {
            "restaurants": [
                {"id": 1, "name": "老北京炸酱面", "cuisine": "中式", "price_level": "¥¥", "avg_rating": 4.5, "address": "朝阳区建国路88号", "description": "三十年老店，地道北京味"},
                {"id": 2, "name": "意式风情披萨", "cuisine": "西式", "price_level": "¥¥¥", "avg_rating": 4.2, "address": "朝阳区三里屯路19号", "description": "正宗意大利窑烤披萨"},
                {"id": 3, "name": "寿司大师", "cuisine": "日式", "price_level": "¥¥¥¥", "avg_rating": 4.8, "address": "朝阳区亮马桥路50号", "description": "米其林推荐寿司店"},
                {"id": 4, "name": "川味馆", "cuisine": "川菜", "price_level": "¥¥", "avg_rating": 4.0, "address": "海淀区中关村大街15号", "description": "地道川菜，麻辣鲜香"},
                {"id": 5, "name": "粤式茶餐厅", "cuisine": "粤菜", "price_level": "¥¥", "avg_rating": 4.3, "address": "朝阳区朝外大街12号", "description": "正宗港式茶点"}
            ],
            "reviews": []
        }
        save_data(default_data)
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/api/restaurants')
def api_restaurants():
    data = load_data()
    return jsonify(data['restaurants'])

@app.route('/api/restaurant/<int:id>')
def api_restaurant_detail(id):
    data = load_data()
    restaurant = None
    for r in data['restaurants']:
        if r['id'] == id:
            restaurant = r
            break
    if restaurant:
        reviews = [r for r in data['reviews'] if r['restaurant_id'] == id]
        return jsonify({'restaurant': restaurant, 'reviews': reviews})
    return jsonify({'error': '餐厅不存在'}), 404

@app.route('/api/search')
def api_search():
    keyword = request.args.get('q', '').lower()
    data = load_data()
    if keyword:
        results = [r for r in data['restaurants'] 
                   if keyword in r['name'].lower() or keyword in r['cuisine'].lower()]
    else:
        results = data['restaurants']
    return jsonify(results)

@app.route('/api/add_review', methods=['POST'])
def api_add_review():
    data = load_data()
    review_data = request.json
    
    new_review = {
        'id': len(data['reviews']) + 1,
        'restaurant_id': review_data['restaurant_id'],
        'rating': review_data['rating'],
        'content': review_data['content'],
        'reviewer': review_data.get('reviewer', '匿名用户'),
        'date': datetime.now().strftime('%Y-%m-%d %H:%M')
    }
    data['reviews'].append(new_review)
    
    restaurant_reviews = [r for r in data['reviews'] if r['restaurant_id'] == review_data['restaurant_id']]
    avg = sum(r['rating'] for r in restaurant_reviews) / len(restaurant_reviews)
    for r in data['restaurants']:
        if r['id'] == review_data['restaurant_id']:
            r['avg_rating'] = round(avg, 1)
            break
    
    save_data(data)
    return jsonify({'success': True, 'review': new_review})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
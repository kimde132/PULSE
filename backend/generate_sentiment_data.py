"""
stocks.json에 한 달치 감정 점수 데이터를 생성하는 스크립트
주가와 연관되지만 완전히 일치하지 않는 규칙과 랜덤성을 적용
"""
import json
import random
from datetime import datetime, timedelta
from collections import defaultdict

def load_stocks_json(file_path):
    """stocks.json 파일 로드"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_existing_data(data):
    """기존 데이터 분석"""
    # 종목별 날짜별 데이터 수집
    stock_dates = defaultdict(set)
    stock_daily_data = defaultdict(dict)  # {stock: {date: {change_rate, close_price}}}
    stock_sentiment_data = defaultdict(dict)  # {stock: {date: sentiment}}
    
    for item in data:
        model = item.get('model', '')
        fields = item.get('fields', {})
        
        if model == 'stocks.stockdaily':
            stock = fields.get('stock')
            date = fields.get('date')
            if stock and date:
                stock_dates[stock].add(date)
                stock_daily_data[stock][date] = {
                    'change_rate': fields.get('change_rate', 0),
                    'close_price': fields.get('close_price', 0),
                }
        
        elif model == 'stocks.stockdailymarkettemperature':
            stock = fields.get('stock')
            date = fields.get('date')
            if stock and date:
                stock_dates[stock].add(date)
                stock_sentiment_data[stock][date] = fields.get('market_temperature', 50)
    
    return stock_dates, stock_daily_data, stock_sentiment_data

def generate_sentiment_from_price(change_rate, base_sentiment=50, volatility=15):
    """
    주가 등락률을 기반으로 감정 점수 생성
    - 등락률이 양수면 감정 점수 증가 (하지만 완전히 일치하지 않음)
    - 등락률이 음수면 감정 점수 감소
    - 랜덤성과 지연 효과 추가
    """
    # 등락률을 감정 점수 변화로 변환 (비선형 변환)
    # 큰 등락률일수록 더 큰 영향, 하지만 완전히 비례하지 않음
    if change_rate > 0:
        # 상승: 감정 점수 증가 (등락률의 0.3~0.7배 정도)
        sentiment_change = change_rate * random.uniform(0.3, 0.7) * 10
    elif change_rate < 0:
        # 하락: 감정 점수 감소 (등락률의 0.4~0.8배 정도)
        sentiment_change = change_rate * random.uniform(0.4, 0.8) * 10
    else:
        sentiment_change = 0
    
    # 랜덤 노이즈 추가 (감정 점수는 주가보다 더 변동적일 수 있음)
    noise = random.uniform(-volatility, volatility)
    
    # 최종 감정 점수 계산
    sentiment = base_sentiment + sentiment_change + noise
    
    # 0-100 범위로 제한
    sentiment = max(0, min(100, int(sentiment)))
    
    return sentiment

def generate_probabilities_from_sentiment(sentiment):
    """
    감정 점수로부터 bearish, neutral, bullish 확률 생성
    """
    # 감정 점수가 높을수록 bullish 확률 증가
    bullish_base = sentiment / 100.0
    bearish_base = (100 - sentiment) / 100.0
    
    # 랜덤성 추가
    bullish_prob = max(0, min(1, bullish_base + random.uniform(-0.15, 0.15)))
    bearish_prob = max(0, min(1, bearish_base + random.uniform(-0.15, 0.15)))
    
    # 정규화
    total = bullish_prob + bearish_prob
    if total > 1:
        bullish_prob /= total
        bearish_prob /= total
        neutral_prob = 0.0
    else:
        neutral_prob = 1.0 - bullish_prob - bearish_prob
    
    return bearish_prob, neutral_prob, bullish_prob

def analyze_sentiment_trend(stock_sentiment_data, stock):
    """종목의 감정 점수 추세 분석"""
    if stock not in stock_sentiment_data or not stock_sentiment_data[stock]:
        return None
    
    sentiments = sorted(stock_sentiment_data[stock].items())
    if len(sentiments) < 2:
        return None
    
    # 최근 5일의 평균과 추세 계산
    recent = sentiments[-5:] if len(sentiments) >= 5 else sentiments
    values = [s[1] for s in recent]
    avg = sum(values) / len(values)
    
    # 추세 계산 (최근 값들의 기울기)
    if len(values) >= 2:
        trend = (values[-1] - values[0]) / len(values)
    else:
        trend = 0
    
    return {
        'avg': avg,
        'trend': trend,
        'latest': values[-1],
        'volatility': max(values) - min(values) if values else 10
    }

def generate_one_month_data(data):
    """한 달치 감정 점수 데이터 생성"""
    stock_dates, stock_daily_data, stock_sentiment_data = analyze_existing_data(data)
    
    # 최신 날짜 찾기
    all_dates = set()
    for dates in stock_dates.values():
        all_dates.update(dates)
    
    if not all_dates:
        print("기존 데이터가 없습니다.")
        return []
    
    latest_date = max(all_dates)
    latest_dt = datetime.strptime(latest_date, '%Y-%m-%d')
    
    # 한 달치 날짜 생성 (주말 제외)
    new_dates = []
    current_dt = latest_dt + timedelta(days=1)
    end_dt = latest_dt + timedelta(days=30)
    
    while current_dt <= end_dt:
        # 주말 제외 (토요일=5, 일요일=6)
        if current_dt.weekday() < 5:
            date_str = current_dt.strftime('%Y-%m-%d')
            # 이미 존재하는 날짜는 제외 (중복 방지)
            if date_str not in all_dates:
                new_dates.append(date_str)
        current_dt += timedelta(days=1)
    
    if not new_dates:
        print("추가할 날짜가 없습니다. (이미 한 달치 데이터가 존재할 수 있습니다)")
        return []
    
    print(f"생성할 날짜: {len(new_dates)}일 ({new_dates[0]} ~ {new_dates[-1]})")
    
    # 최대 PK 찾기
    max_pk = max([item.get('pk', 0) for item in data], default=0)
    new_pk = max_pk + 1
    
    new_items = []
    
    # 각 종목별로 데이터 생성
    for stock in stock_dates.keys():
        # 해당 종목의 최신 감정 점수와 추세 분석
        latest_sentiment = 50  # 기본값
        trend_info = None
        
        if stock in stock_sentiment_data and stock_sentiment_data[stock]:
            sentiments = sorted(stock_sentiment_data[stock].items())
            latest_sentiment = sentiments[-1][1]
            trend_info = analyze_sentiment_trend(stock_sentiment_data, stock)
        
        # 이전 감정 점수 추적 (지연 효과를 위해)
        prev_sentiment = latest_sentiment
        momentum = 0  # 모멘텀 (연속된 변화 방향)
        
        for i, date in enumerate(new_dates):
            # 주가 데이터가 있으면 사용
            if stock in stock_daily_data and date in stock_daily_data[stock]:
                change_rate = stock_daily_data[stock][date]['change_rate']
                sentiment = generate_sentiment_from_price(change_rate, prev_sentiment)
            else:
                # 주가 데이터가 없으면 기존 패턴 기반 생성
                # 1. 추세 반영 (기존 추세가 있으면 약간 반영)
                trend_factor = 0
                if trend_info:
                    trend_factor = trend_info['trend'] * random.uniform(0.3, 0.7)
                
                # 2. 모멘텀 반영 (연속된 변화 방향)
                momentum_factor = momentum * random.uniform(0.2, 0.4)
                
                # 3. 랜덤 변화 (변동성에 따라)
                volatility = trend_info['volatility'] if trend_info else 10
                random_change = random.uniform(-volatility * 0.5, volatility * 0.5)
                
                # 4. 평균 회귀 (평균값으로 돌아가려는 경향)
                mean_reversion = 0
                if trend_info:
                    mean_reversion = (trend_info['avg'] - prev_sentiment) * random.uniform(0.05, 0.15)
                
                # 최종 변화량
                total_change = trend_factor + momentum_factor + random_change + mean_reversion
                sentiment = prev_sentiment + total_change
                sentiment = max(0, min(100, int(sentiment)))
                
                # 모멘텀 업데이트 (변화 방향 추적)
                if abs(total_change) > 2:
                    momentum = 1 if total_change > 0 else -1
                else:
                    momentum *= 0.7  # 모멘텀 감쇠
            
            # 확률 생성
            bearish_prob, neutral_prob, bullish_prob = generate_probabilities_from_sentiment(sentiment)
            
            # sample_count 랜덤 생성 (10~30 사이)
            sample_count = random.randint(10, 30)
            
            # 새 아이템 생성
            new_item = {
                "model": "stocks.stockdailymarkettemperature",
                "pk": new_pk,
                "fields": {
                    "stock": stock,
                    "date": date,
                    "bearish_prob": round(bearish_prob, 10),
                    "neutral_prob": round(neutral_prob, 10),
                    "bullish_prob": round(bullish_prob, 10),
                    "market_temperature": sentiment,
                    "sample_count": sample_count,
                    "created_at": f"{date}T15:00:00Z"
                }
            }
            
            new_items.append(new_item)
            new_pk += 1
            prev_sentiment = sentiment  # 다음 날을 위해 업데이트
    
    print(f"생성된 데이터: {len(new_items)}개 항목")
    return new_items

def main():
    file_path = 'stocks/fixtures/stocks.json'
    
    print("stocks.json 파일 로드 중...")
    data = load_stocks_json(file_path)
    print(f"기존 데이터: {len(data)}개 항목")
    
    print("\n한 달치 감정 점수 데이터 생성 중...")
    new_items = generate_one_month_data(data)
    
    if new_items:
        # 기존 데이터에 추가
        data.extend(new_items)
        
        # 파일 저장
        print(f"\n총 {len(data)}개 항목을 파일에 저장 중...")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print("완료!")
    else:
        print("생성된 데이터가 없습니다.")

if __name__ == '__main__':
    main()


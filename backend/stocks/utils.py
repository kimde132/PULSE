from pykrx import stock as krx
from datetime import datetime, timedelta
from .models import Stock, StockDaily
import time

def update_stock_prices():
    """
    오늘 날짜의 주가(종가, 등락률, 시가총액)를 수집하여
    1. StockDaily에 저장 (히스토리)
    2. Stock 정보를 최신으로 갱신 (현재가/시총 업데이트)
    """
    # 간단하게 '오늘'로 설정 (주말/휴일이면 데이터가 없어서 그냥 넘어갑니다)
    today = datetime.now().strftime("%Y%m%d")
    today_date = datetime.now().date()
    
    # DB에 있는 모든 종목 가져오기
    stocks = Stock.objects.all()
    print(f"[{today}] 주가 데이터 업데이트 시작 (대상: {len(stocks)}개)")

    success_count = 0
    
    for stock_obj in stocks:
        try:
            # 1. 시세 데이터 가져오기 (종가, 등락률, 거래량)
            df_ohlcv = krx.get_market_ohlcv(today, today, stock_obj.stock_id)
            
            # 2. 시가총액 데이터 가져오기
            df_cap = krx.get_market_cap(today, today, stock_obj.stock_id)
            
            # 데이터가 둘 다 있어야 진행
            if df_ohlcv.empty or df_cap.empty:
                continue

            # 데이터 추출
            close_price = int(df_ohlcv.iloc[0]['종가'])
            change_rate = float(df_ohlcv.iloc[0]['등락률'])
            volume = int(df_ohlcv.iloc[0]['거래량'])
            market_cap = int(df_cap.iloc[0]['시가총액'])

            # 3. StockDaily에 저장
            StockDaily.objects.update_or_create(
                stock=stock_obj,
                date=today_date,
                defaults={
                    'close_price': close_price,
                    'change_rate': change_rate,
                    'market_cap': market_cap,
                    'volume': volume
                }
            )

            # 4. Stock 테이블 최신값 갱신
            stock_obj.market_cap = market_cap
            stock_obj.save()
            
            success_count += 1

        except Exception as e:
            print(f"Error updating {stock_obj.stock_name}: {e}")
            continue

    print(f"✅ 업데이트 완료: {success_count}개 종목 처리됨")


def fill_past_data(days=30):
    """
    최근 N일치 데이터를 한 번에 수집 (초기 데이터 구축용)
    """
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
    
    stocks = Stock.objects.all()
    print(f"📊 과거 데이터 수집 시작 ({start_date} ~ {end_date})")

    for stock_obj in stocks:
        print(f"Processing {stock_obj.stock_name}...")
        try:
            # 기간 조회 (OHLCV)
            df_ohlcv = krx.get_market_ohlcv(start_date, end_date, stock_obj.stock_id)
            # 기간 조회 (시가총액)
            df_cap = krx.get_market_cap(start_date, end_date, stock_obj.stock_id)
            
            # 날짜별로 반복하며 저장
            for date_idx, row in df_ohlcv.iterrows():
                # date_idx는 Timestamp 객체 -> date 객체로 변환
                target_date = date_idx.date()
                
                # 같은 날짜의 시가총액 찾기
                try:
                    cap_row = df_cap.loc[date_idx]
                    market_cap = int(cap_row['시가총액'])
                except:
                    market_cap = 0

                StockDaily.objects.update_or_create(
                    stock=stock_obj,
                    date=target_date,
                    defaults={
                        'close_price': int(row['종가']),
                        'change_rate': float(row['등락률']),
                        'volume': int(row['거래량']),
                        'market_cap': market_cap
                    }
                )
        except Exception as e:
            print(f"Error: {e}")
            
    print("✅ 과거 데이터 수집 완료!")
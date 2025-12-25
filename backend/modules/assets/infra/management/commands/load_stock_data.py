import pandas as pd
import os
from django.conf import settings  # settings 추가
from django.core.management.base import BaseCommand
from django.db import transaction
# Import 경로 수정 (stock_info -> apps.stocks)
from modules.assets.infra.models import Stock, Industry

class Command(BaseCommand):
    help = 'CSV 파일로부터 산업 및 주식 정보를 로드합니다.'

    def handle(self, *args, **options):
        self.stdout.write("--- 데이터 로드 작업 시작 ---")

        # 경로 설정 수정: settings.BASE_DIR을 사용하여 backend 폴더 기준 절대 경로 확보
        # (전제: backend/data/data_1255_20251220.csv 위치에 파일이 있어야 함)
        file_path = os.path.join(settings.BASE_DIR, 'data', 'data_1255_20251220.csv')

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f"파일을 찾을 수 없습니다: {file_path}"))
            return

        try:
            self.load_csv_data(file_path)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"오류 발생: {e}"))

    def load_csv_data(self, file_path):
        self.stdout.write(f">> CSV 로드 중... ({file_path})")

        try:
            df = pd.read_csv(file_path, encoding='cp949')
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding='utf-8')

        df.rename(columns={
            '종목코드': 'stock_id', '종목명': 'stock_name', 
            '업종명': 'industry_name', '시가총액': 'market_cap'
        }, inplace=True)

        # 전처리 로직 (기존 동일)
        df['market_cap'] = df['market_cap'].astype(str).str.replace(',', '', regex=True)
        df['market_cap'] = pd.to_numeric(df['market_cap'], errors='coerce').fillna(0).astype(int)
        df['stock_id'] = df['stock_id'].astype(str).str.zfill(6)
        df['industry_name'] = df['industry_name'].fillna('기타').astype(str).str.strip()

        # ---------------------------------------------------------
        # 2. 산업(Industry) 데이터 저장
        # ---------------------------------------------------------
        self.stdout.write(">> 산업 정보 동기화 중...")
        
        unique_industries = df['industry_name'].unique()
        
        for ind_name in unique_industries:
            if ind_name:
                Industry.objects.get_or_create(industry_name=ind_name)

        industry_map = {ind.industry_name: ind for ind in Industry.objects.all()}
        self.stdout.write(f"   - {len(industry_map)}개 산업 카테고리 준비 완료")

        # ---------------------------------------------------------
        # 3. 주식(Stock) 데이터 저장
        # ---------------------------------------------------------
        self.stdout.write(">> 주식 정보 저장 중 (시가총액 순)...")

        df = df.sort_values(by='market_cap', ascending=False)
        stock_list = []
        
        for _, row in df.iterrows():
            ind_name = row['industry_name']
            industry_instance = industry_map.get(ind_name)

            stock_list.append(Stock(
                stock_id=row['stock_id'],
                stock_name=row['stock_name'],
                industry=industry_instance,
                market_cap=row['market_cap']
            ))

        with transaction.atomic():
            Stock.objects.bulk_create(
                stock_list, 
                update_conflicts=True, 
                unique_fields=['stock_id'], 
                update_fields=['stock_name', 'industry', 'market_cap']
            )

        self.stdout.write(self.style.SUCCESS(f"--- 총 {len(stock_list)}개 종목 로드 완료 ---"))
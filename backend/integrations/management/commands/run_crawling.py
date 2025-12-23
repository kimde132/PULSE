# from django.core.management.base import BaseCommand
# from integrations.services.data_collection_service import DataCollectionService

# class Command(BaseCommand):
#     help = '시가총액 상위 100개 종목의 유튜브 영상과 토스 댓글을 수집합니다.'

#     def handle(self, *args, **options):
#         self.stdout.write("데이터 수집을 시작합니다...")
        
#         service = DataCollectionService()
#         service.collect_all_stocks()
        
#         self.stdout.write(self.style.SUCCESS("데이터 수집이 완료되었습니다."))

from django.core.management.base import BaseCommand
from integrations.services.data_collection_service import DataCollectionService

class Command(BaseCommand):
    help = 'DB에 저장된 시가총액 상위 100개 종목의 유튜브 영상과 토스 댓글을 수집합니다.'

    def handle(self, *args, **options):
        # 시작 메시지 출력
        self.stdout.write(self.style.WARNING("데이터 수집을 시작합니다... (브라우저는 백그라운드에서 실행됩니다)"))

        try:
            # 서비스 인스턴스 생성 및 수집 실행
            service = DataCollectionService()
            service.collect_all_stocks()
            
            # 성공 메시지 출력
            self.stdout.write(self.style.SUCCESS("✅ 모든 데이터 수집 및 저장이 완료되었습니다!"))
            
        except Exception as e:
            # 에러 메시지 출력
            self.stdout.write(self.style.ERROR(f"❌ 오류 발생: {str(e)}"))
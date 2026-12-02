# 네이버 블로그 이미지 — 2027년 1월부터 바뀌는 대출 4가지 + 12~1월 줍줍 (2026-12-02, 네이비)
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/blog_2027'
sys.argv = [sys.argv[0], OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_exit  # noqa: F401  (폰트 스텁)
from blog_seizure import Card, steps, table, kakao_card, CORAL, WHITE, RED, YEL
GREEN = (52, 210, 140)


def naver():
    o = f'{OUT}/naver'; os.makedirs(o, exist_ok=True)
    c = Card('naver', 820); c.y = 170
    c.chip('D-30 · 2027.1.1 시행', center=True)
    c.title([('내년 1월 1일부터', 0), ('대출 규칙 4가지 바뀐다', 1)], 92, center=True)
    c.text('DSR 소득 · 전세대출 · 보증비율 · 지방 스트레스DSR', 36, center=True)
    c.text('+ 12~1월 줍줍 보너스', 36, col=YEL, center=True); c.save(f'{o}/00.jpg', fixed=True)

    c = Card('naver', 2200); c.chip('① DSR 소득 계산')
    c.title([('성과급 받았다면', 0), ('한도가 줄 수 있어요', 1)])
    table(c, ['소득 상승률', 'DSR 인정 소득'], [('20% 이하', '최근 1년 소득'), ('20% 초과', '최근 2년 평균'), ('30% 초과', '최근 3년 평균'),
                                          ('소득이 줄었을 때', '최근 1년 (보수적)')], [0.45, 0.55], rh=100)
    c.text('예) 5천 → 5천 → 7천(+40%)이면 3년 평균 약 5,667만 원으로 계산', 28); c.save(f'{o}/01.jpg')

    c = Card('naver', 2200); c.chip('② 비거주 1주택자', CORAL)
    c.title([('셋 다 해당하면', 0), ('전세대출 신규·연장 X', 1)])
    steps(c, [('수도권·규제지역 아파트 1채', '부부 합산 기준'), ('그 집을 세 주는 중', '부모·자녀에게 임대한 건 예외'),
              ('부부 모두 실거주한 적 없음', '한 번이라도 살았으면 대상 아님')], numcol=CORAL, h=128)
    c.text('보증기관(HF·HUG·SGI) 전세보증이 막혀 사실상 대출 불가', 28); c.save(f'{o}/02.jpg')

    c = Card('naver', 2200); c.chip('③ 1주택자 전세 보증비율')
    c.title([('보증비율 10%p 다운', 1), ('은행 심사는 더 깐깐하게', 0)])
    table(c, ['지역', '지금 → 2027.1.1'], [('수도권·규제지역', '80% → 70%'), ('그 외 지역', '90% → 80%'), ('무주택자', '현행 유지')], [0.45, 0.55], rh=100)
    c.text('보증이 줄어든 만큼 은행이 떠안는 위험↑ → 한도·심사 영향', 28); c.save(f'{o}/03.jpg')

    c = Card('naver', 2200); c.chip('④ 지방 주담대', RED)
    c.title([('스트레스 DSR 유예', 0), ('12월 31일 종료 예정', 1)])
    table(c, ['변동형 가산금리', '금리'], [('지금 (2단계)', '0.75%'), ('연장 안 되면 (3단계)', '1.5%'), ('수도권·규제지역', '3.0% (그대로)')], [0.55, 0.45], rh=100)
    c.text('그동안 유예 땐 연내 매매계약 + 계약금 납부분은 종전 규정 적용', 28)
    c.text('※ 서울·경기·인천 제외 · 연장 여부는 이달 발표 확인', 26); c.save(f'{o}/04.jpg')

    c = Card('naver', 2200); c.chip('그대로 & 새로', GREEN)
    c.title([('바뀌지 않는 것도', 0), ('꼭 알아두세요', 1)])
    steps(c, [('수도권·규제 주담대 최대 6억', '주택가격 구간별로 더 낮을 수 있음'), ('규제지역 LTV 40%', '무주택·처분조건부 1주택 기준'),
              ('DSR 은행 40% · 2금융 50%', '총대출 1억 초과 시'), ('NEW 청년미래보금자리론', '만 39세 이하 생애최초 · 2027년 1월 출시 목표')], numcol=GREEN, h=118)
    c.save(f'{o}/05.jpg')

    c = Card('naver', 2200); c.chip('BONUS · 12~1월 줍줍', YEL)
    c.title([('규제지역 줍줍', 0), ('지금이 막차일 수도', 1)])
    steps(c, [('LH 우선매입 → 공공임대', '수도권 규제지역 잔여·취소 물량, 법령 개정 12월 추진'),
              ('12월 디에이치 반포124', '서초 · 일반분양 1,801가구'),
              ('12월 북서울 하늘채 시그니프', '강북 번동 모아타운'),
              ('1~2월 미계약·취소분', '무순위 공고 수시 확인 → 청약홈 알림 ON')], h=118)
    c.save(f'{o}/06.jpg')

    c = Card('naver', 2200); c.chip('LTV연구소에서는', GREEN)
    c.title([('당첨 후 잔금 걱정?', 0), ('매매자금 최대 65%', 1)])
    c.text('바뀐 규정 기준으로 우리 집 한도·부족금부터 계산해두세요', 30, col=WHITE)
    c.y += 10; kakao_card(c, secret=False)
    c.text('소득·신용·심사 조건에 따라 한도는 달라요', 26); c.save(f'{o}/07.jpg')


if __name__ == '__main__':
    naver(); print('ok', OUT)

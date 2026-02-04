import re
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from config.config import FUND_CODE_MAP


class FundParser:
    """자금내역 메일의 HTML 테이블을 파싱하는 클래스"""

    def __init__(self):
        self.fund_code_map = FUND_CODE_MAP

    def parse_email_html(self, html_content: str) -> List[Dict]:
        """
        이메일 HTML에서 자금내역 테이블을 파싱합니다.

        Returns:
            List[Dict]: 파싱된 자금내역 리스트
            [
                {
                    'fund_code': '272325',
                    'mapped_code': '#60C0',
                    'fund_name': 'K-Index',
                    'manager': 'KB자산운용',
                    'amount': 12.0,
                    'amount_str': '+12.0',
                    'type': 'deposit',  # deposit(입금) or withdraw(인출)
                    'date': '2026-02-02',
                    'mail_type': 'general'  # general(일반) or retirement(퇴직연금)
                }
            ]
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        tables = soup.find_all('table')

        results = []
        for table in tables:
            parsed = self._parse_table(table)
            if parsed:
                results.extend(parsed)

        return results

    def _parse_table(self, table) -> List[Dict]:
        """테이블을 파싱하여 자금내역을 추출합니다."""
        rows = table.find_all('tr')
        if len(rows) < 3:
            return []

        # 모든 행의 텍스트를 확인하여 헤더 행 찾기
        header_row_idx = -1
        for idx, row in enumerate(rows):
            row_text = row.get_text().lower()
            if 'fund code' in row_text or 'fundcode' in row_text:
                header_row_idx = idx
                break
            elif '펀드유형' in row_text or '자금(억)' in row_text:
                header_row_idx = idx
                break

        if header_row_idx == -1:
            return []

        header_row = rows[header_row_idx]
        headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
        header_text = ' '.join(headers).lower()
        data_rows = rows[header_row_idx + 1:]  # 헤더 이후 행들만

        # 테이블 유형 감지
        if 'fund code' in header_text or 'fundcode' in header_text:
            return self._parse_general_table(data_rows, headers)
        elif '펀드유형' in header_text or '자금(억)' in header_text:
            return self._parse_retirement_table(data_rows, headers)

        return []

    def _parse_general_table(self, rows, headers) -> List[Dict]:
        """일반 K-Index 테이블 파싱 (유형 1)"""
        results = []
        current_date = ''
        current_fund_name = ''
        current_manager = ''

        for row in rows:  # 이미 헤더 제외된 data_rows
            cells = row.find_all(['td', 'th'])
            if len(cells) < 4:
                continue

            cell_values = [cell.get_text(strip=True) for cell in cells]

            # 날짜가 있으면 업데이트 (YYYY-MM-DD 패턴)
            if cell_values[0] and re.match(r'\d{4}-\d{2}-\d{2}', cell_values[0]):
                current_date = cell_values[0]

            # 펀드명/운용사가 있으면 업데이트
            if len(cell_values) > 1 and cell_values[1]:
                current_fund_name = cell_values[1]
            if len(cell_values) > 2 and cell_values[2]:
                current_manager = cell_values[2]

            # Fund Code와 금액 추출
            fund_code = None
            amount_str = None

            for i, val in enumerate(cell_values):
                # 6자리 숫자 = Fund Code
                if re.match(r'^\d{6}$', val):
                    fund_code = val
                # 금액 패턴 (+12.0, -1.00, 0.0 등)
                elif re.match(r'^[+-]?\d+\.?\d*$', val) and fund_code:
                    if amount_str is None:  # 첫 번째 금액(T+0)만 사용
                        amount_str = val
                        break

            if fund_code and amount_str:
                amount = self._parse_amount(amount_str)
                if amount != 0:  # 0이 아닌 것만 추가
                    results.append({
                        'fund_code': fund_code,
                        'mapped_code': self.fund_code_map.get(fund_code, f'#{fund_code}'),
                        'fund_name': current_fund_name or 'K-Index',
                        'manager': current_manager or 'KB자산운용',
                        'amount': amount,
                        'amount_str': amount_str,
                        'type': 'deposit' if amount > 0 else 'withdraw',
                        'date': current_date,
                        'mail_type': 'general'
                    })

        return results

    def _parse_retirement_table(self, rows, headers) -> List[Dict]:
        """퇴직연금 K-Index 테이블 파싱 (유형 2)"""
        results = []

        # 헤더에서 컬럼 인덱스 찾기
        col_indices = {}
        for i, h in enumerate(headers):
            h_lower = h.lower()
            if '펀드코드' in h or re.match(r'^\d{6}$', h):
                col_indices['fund_code'] = i
            elif '펀드유형' in h:
                col_indices['fund_type'] = i
            elif '운용사' in h:
                col_indices['manager'] = i
            elif '자금' in h:
                col_indices['amount'] = i
            elif '구분' in h:
                col_indices['category'] = i
            elif re.match(r'\d{4}-\d{2}-\d{2}', h):
                col_indices['date'] = i

        current_date = ''

        for row in rows:  # 이미 헤더 제외된 data_rows
            cells = row.find_all(['td', 'th'])
            cell_values = [cell.get_text(strip=True) for cell in cells]

            if len(cell_values) < 4:
                continue

            # 날짜 추출
            for val in cell_values:
                if re.match(r'\d{4}-\d{2}-\d{2}', val):
                    current_date = val
                    break

            # 펀드코드 찾기
            fund_code = None
            for val in cell_values:
                if re.match(r'^\d{6}$', val):
                    fund_code = val
                    break

            # 금액 찾기 (자금 컬럼) - 6자리 펀드코드 제외
            amount_str = None
            for val in cell_values:
                # 6자리 숫자(펀드코드)는 제외, 소수점 포함된 금액만
                if re.match(r'^[+-]?\d+\.\d+$', val) and val not in ['0.0', '0.00']:
                    amount_str = val
                    break

            # 펀드유형/운용사 추출
            fund_type = ''
            manager = ''
            for val in cell_values:
                if '인덱스' in val or '혼합' in val or 'Passive' in val.lower():
                    fund_type = val
                if '운용' in val:
                    manager = val

            if fund_code and amount_str:
                amount = self._parse_amount(amount_str)
                if amount != 0:  # 0이 아닌 것만 추가
                    results.append({
                        'fund_code': fund_code,
                        'mapped_code': self.fund_code_map.get(fund_code, f'#{fund_code}'),
                        'fund_name': fund_type or '퇴직연금 K-Index',
                        'manager': manager or 'KB자산운용',
                        'amount': amount,
                        'amount_str': amount_str,
                        'type': 'deposit' if amount > 0 else 'withdraw',
                        'date': current_date,
                        'mail_type': 'retirement'
                    })

        return results

    def _parse_amount(self, amount_str: str) -> float:
        """금액 문자열을 float로 변환"""
        try:
            # 공백, 콤마 제거
            cleaned = amount_str.replace(' ', '').replace(',', '')
            return float(cleaned)
        except ValueError:
            return 0.0

    def filter_non_zero(self, fund_list: List[Dict]) -> List[Dict]:
        """금액이 0이 아닌 항목만 필터링"""
        return [f for f in fund_list if f['amount'] != 0]

    def format_summary(self, fund_list: List[Dict], date: str = '') -> str:
        """텔레그램 알람용 요약 문자열 생성"""
        if not fund_list:
            return f"[최종] 금일 자금내역 없음 ({date})" if date else "[최종] 금일 자금내역 없음"

        # 날짜 추출
        if not date and fund_list:
            date = fund_list[0].get('date', '')

        lines = [f"[자금내역] {date}", ""]

        # 유형별로 그룹핑
        general = [f for f in fund_list if f['mail_type'] == 'general']
        retirement = [f for f in fund_list if f['mail_type'] == 'retirement']

        total_amount = 0

        if general:
            lines.append("[K-Index 일반]")
            for f in general:
                arrow = "(+)" if f['type'] == 'deposit' else "(-)"
                type_str = "입금" if f['type'] == 'deposit' else "인출"
                lines.append(f"  {f['mapped_code']} ({f['fund_code']}): {f['amount_str']}억 {type_str} {arrow}")
                total_amount += f['amount']
            lines.append("")

        if retirement:
            lines.append("[K-Index 퇴직연금]")
            for f in retirement:
                arrow = "(+)" if f['type'] == 'deposit' else "(-)"
                type_str = "입금" if f['type'] == 'deposit' else "인출"
                lines.append(f"  {f['mapped_code']} ({f['fund_code']}): {f['amount_str']}억 {type_str} {arrow}")
                total_amount += f['amount']
            lines.append("")

        # 합계
        total_str = f"+{total_amount:.1f}" if total_amount > 0 else f"{total_amount:.1f}"
        lines.append(f"<b>합계: {total_str}억</b>")

        return "\n".join(lines)

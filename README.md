# Selenium 프로젝트 기본 세팅

이 프로젝트는 Python 기반 Selenium 테스트/스크래핑 개발을 위한 기본 템플릿입니다.

## 요구사항

- Python 3.11 이상
- Chrome 브라우저 설치

## 설치

1. 가상환경 생성

```powershell
python -m venv .venv
```

2. 가상환경 활성화

```powershell
.\.venv\Scripts\Activate.ps1
```

3. 의존성 설치

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 실행

```powershell
python src/selenium_example.py
```

## 테스트

```powershell
python -m pytest
```

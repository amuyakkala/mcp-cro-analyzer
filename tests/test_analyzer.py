import pytest
from src.analyzer import PageAnalyzer, MetricsBuilder
from src.metrics import PageMetrics

def test_page_analyzer_basic():
    """Test basic HTML parsing"""
    html = """
    <html>
        <head><title>Test Page</title></head>
        <body>
            <h1>Main Heading</h1>
            <button class="btn-primary">Sign Up</button>
            <form>
                <input type="email" required>
                <input type="password" required>
            </form>
        </body>
    </html>
    """
    
    data = PageAnalyzer.fetch_and_parse(html)
    
    assert data['title'] == 'Test Page'
    assert data['h1_present'] is True
    assert data['cta_count'] >= 1
    assert data['forms'] == 1
    assert data['form_fields'] == 2


def test_metrics_builder():
    """Test metrics building"""
    page_data = {
        'title': 'Test',
        'h1_present': True,
        'cta_count': 2,
        'forms': 1,
        'form_fields': 5,
        'mobile_viewport': True,
        'trust_signals': 2,
        'word_count': 500,
    }
    
    metrics = MetricsBuilder.build("https://test.com", page_data)
    
    assert metrics.url == "https://test.com"
    assert metrics.h1_present is True
    assert metrics.cta_count == 2
    assert metrics.form_fields_avg == 5.0


def test_empty_html():
    """Test handling of minimal HTML"""
    html = "<html><body></body></html>"
    
    data = PageAnalyzer.fetch_and_parse(html)
    
    assert data['h1_present'] is False
    assert data['cta_count'] == 0
    assert data['forms'] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
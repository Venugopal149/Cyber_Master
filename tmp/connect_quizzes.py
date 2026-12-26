from pathlib import Path
import re
p=Path('frontend/quiz.html');s=p.read_text(encoding='utf-8');s=re.sub(r'<main\b[^>]*>[\s\S]*?</main>','<main class="container"><p>Loading lesson quizzes...</p></main>',s,count=1);s=re.sub(r'<script>\s*[\s\S]*?</script>','<script type="module" src="/js/lesson-quizzes.js"></script>',s,count=1);s=s.replace('</head>','<link rel="stylesheet" href="/css/lesson-quizzes.css">\n</head>');p.write_text(s,encoding='utf-8')

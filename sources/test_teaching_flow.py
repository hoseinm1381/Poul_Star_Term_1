import sys, unittest, importlib, importlib.util, re, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'sources'))

class FlowTests(unittest.TestCase):
    def module(self):
        self.assertIsNotNone(importlib.util.find_spec('teaching_flow'), 'Shared ordered teaching flow is not implemented yet')
        m = importlib.import_module('teaching_flow')
        return m

    def test_every_activity_has_executable_instruction_and_observable_outcome(self):
        m = self.module()
        for n in range(1, 13):
            flow = m.lesson_flow(n)
            self.assertEqual({s['stage'] for s in flow}, {1, 2, 3})
            self.assertEqual(len({s['id'] for s in flow}), len(flow))
            for s in flow:
                for key in ('say', 'predict', 'actions', 'expected', 'repair', 'when'):
                    self.assertTrue(s[key], (n, s['id'], key))
            self.assertEqual([x['stage'] for x in flow], sorted(x['stage'] for x in flow))

    def test_live_ai_and_fixture_have_distinct_messages_in_correct_order(self):
        m = self.module()
        ps = {x['key']: x for x in m.lesson_prompts(8)}
        self.assertIn('3a', ps)
        self.assertIn('3b', ps)
        self.assertNotIn('fixture', ps['3a']['text'])
        self.assertIn('fixture', ps['3b']['text'])
        fs = m.lesson_flow(8)
        live = next(i for i, x in enumerate(fs) if x.get('prompt') == '3a')
        fixture = next(i for i, x in enumerate(fs) if x.get('prompt') == '3b')
        self.assertLess(live, fixture)

    def test_finale_has_human_observation_between_handoff_and_fix(self):
        flow = self.module().lesson_flow(12)
        p1 = next(i for i, x in enumerate(flow) if x.get('prompt') == '1')
        p2 = next(i for i, x in enumerate(flow) if x.get('prompt') == '2')
        self.assertTrue(any(not x.get('prompt') and x.get('human') for x in flow[p1+1:p2]))

    def test_manager_setup_is_executable_between_identity_and_permissions(self):
        m=self.module();flow=m.lesson_flow(7)
        p1=next(i for i,x in enumerate(flow) if x.get('prompt')=='1')
        p2=next(i for i,x in enumerate(flow) if x.get('prompt')=='2')
        setup=[x for x in flow[p1+1:p2] if x.get('prompt')]
        self.assertTrue(setup,'Manager setup must occur inline before permission construction/testing')
        prompts={p['key']:p['text'] for p in m.lesson_prompts(7)}
        text=' '.join(prompts[x['prompt']] for x in setup)
        for token in ('scripts/promote.mjs','DB_FILE','بساز','ثبت‌نام','خروج','ورود'):
            self.assertIn(token,text)

    def test_status_does_not_repeat_the_backup_prompt(self):
        status=next(x for x in self.module().lesson_flow(2) if x['id']=='status')
        self.assertNotIn('پرامپت ۱',' '.join(status['actions']))
        self.assertNotIn('پیام ۱',' '.join(status['actions']))

    def test_prepared_ai_sample_has_complete_alternative_commands(self):
        from refresh_teacher_docs import render_start
        for n in range(8,13):
            text=render_start(n)
            for token in ('npm.cmd run dev','set &quot;DB_FILE=','node scripts\\configure-ai.mjs',f'API_PORT={6300+n}',f'WEB_PORT={5300+n}'):
                self.assertIn(token,text,(n,token))
        ps={p['key']:p['text'] for p in self.module().lesson_prompts(8)}
        self.assertTrue(any('configure-ai.mjs' in t and 'بساز' in t for t in ps.values()))

    def test_linear_html_keeps_human_step_and_prompt_returns(self):
        self.module()
        from guide_layout import render_session
        s = render_session(12)
        p1 = s.index('id="s12-prompt-1"')
        human = s.index('id="s12-activity-guests"')
        p2 = s.index('id="s12-prompt-2"')
        self.assertLess(p1, human)
        self.assertLess(human, p2)
        self.assertIn('داستان امروز', s)
        first=s.split('</section>',1)[0]
        self.assertNotIn('class="prompt-box"',first)
        self.assertEqual(s.count('class="doc-page"'),9)
        self.assertNotIn('s12-completion',s)
        self.assertIn('CURRICULUM_COMPLETION_FA.pdf',s)

    def test_content_and_exercise_numeric_contracts_are_preserved(self):
        baseline = json.loads((ROOT / 'sources/reference/lesson_contract_before_refresh.json').read_text(encoding='utf8'))
        from session_content import SESSIONS
        current = json.loads((ROOT/'sources/companion_exercises.json').read_text(encoding='utf8'))
        replaced_exercises = {1: {3, 5}, 2: {4, 5}}
        self.assertEqual(len(current), 12)
        for n in range(1,13):
            old=baseline['sessions'][str(n)]
            for field in ('schedule','goal','checks','prompts'):
                if n == 1 and field == 'schedule':
                    self.assertEqual([time for time, _ in SESSIONS[n][field]], [time for time, _ in old[field]])
                elif n == 1 and field == 'prompts':
                    self.assertEqual([title for title, _ in SESSIONS[n][field]], [title for title, _ in old[field]])
                elif n == 1 and field == 'checks':
                    self.assertEqual(SESSIONS[n][field][1:3], old[field][1:3])
                    self.assertEqual(SESSIONS[n][field][4:], old[field][4:])
                elif n == 2 and field == 'schedule':
                    ranges = [tuple(map(int, time.split('–'))) for time, _ in SESSIONS[n][field]]
                    self.assertEqual(ranges[0][0], 0)
                    self.assertEqual(ranges[-1][1], 120)
                    self.assertEqual([end for _, end in ranges[:-1]], [start for start, _ in ranges[1:]])
                elif n == 2 and field == 'prompts':
                    self.assertEqual(SESSIONS[n][field][0], tuple(old[field][0]))
                    self.assertEqual(SESSIONS[n][field][1][0], old[field][1][0])
                    self.assertEqual(SESSIONS[n][field][2], tuple(old[field][2]))
                    self.assertEqual(len(SESSIONS[n][field]), 5)
                elif n == 2 and field == 'checks':
                    self.assertEqual(SESSIONS[n][field][:len(old[field])], old[field])
                elif n == 3 and field == 'schedule':
                    self.assertEqual(SESSIONS[n][field][-4:], [tuple(x) for x in old[field][-4:]])
                    ranges = [tuple(map(int, time.split('–'))) for time, _ in SESSIONS[n][field]]
                    self.assertEqual(ranges[0][0], 0)
                    self.assertEqual([end for _, end in ranges[:-1]], [start for start, _ in ranges[1:]])
                elif n == 4 and field == 'schedule':
                    ranges = [tuple(map(int, time.split('–'))) for time, _ in SESSIONS[n][field]]
                    self.assertEqual((ranges[0][0], ranges[-1][1]), (0, 120))
                    self.assertEqual([end for _, end in ranges[:-1]], [start for start, _ in ranges[1:]])
                elif n == 4 and field == 'prompts':
                    self.assertEqual(len(SESSIONS[n][field]), 7)
                    self.assertIn('تأیید حذف', SESSIONS[n][field][5][1])
                elif n == 4 and field == 'checks':
                    self.assertEqual(len(SESSIONS[n][field]), len(old[field]) + 1)
                elif n == 5 and field == 'schedule':
                    self.assertEqual([time for time, _ in SESSIONS[n][field]], [time for time, _ in old[field]])
                elif n == 5 and field == 'goal':
                    self.assertIn('React/TypeScript', SESSIONS[n][field])
                    self.assertIn('فیلتر وضعیت', SESSIONS[n][field])
                elif n == 5 and field == 'checks':
                    self.assertEqual(SESSIONS[n][field][:3], old[field][:3])
                    self.assertIn('شمار کلِ مشترک', SESSIONS[n][field][3])
                    self.assertIn('پیام همان ردیف', SESSIONS[n][field][4])
                elif n == 5 and field == 'prompts':
                    self.assertEqual(len(SESSIONS[n][field]), len(old[field]))
                    self.assertIn('وضعیت جدیدش', SESSIONS[n][field][1][1])
                elif n in (6, 9, 10) and field == 'prompts':
                    kept = {6: (0, 1), 9: (0, 1, 2), 10: (1,)}
                    for i in kept[n]:
                        self.assertEqual(SESSIONS[n][field][i], tuple(old[field][i]))
                else:
                    self.assertEqual(SESSIONS[n][field], old[field] if field not in ('schedule','prompts') else [tuple(x) for x in old[field]])
            self.assertEqual(len(current[n-1]['exercises']),5)
            comparisons = zip(baseline['exercises'][n-1]['exercises'], current[n-1]['exercises'])
            for number, (before, after) in enumerate(comparisons, 1):
                if number in replaced_exercises.get(n, ()):
                    continue
                for field in ('mission','prompt','test'):
                    self.assertEqual(re.findall(r'[0-9۰-۹]+',before[field]),re.findall(r'[0-9۰-۹]+',after[field]),(n,field))

    def test_new_workshops_have_six_or_more_ordered_prompts(self):
        from guide_layout import render_session
        from teaching_extensions import EXTRA_STEPS
        for n, additions in EXTRA_STEPS.items():
            self.assertEqual(len(additions), 3)
            flow = self.module().lesson_flow(n)
            shown = [activity['prompt'] for activity in flow if activity['prompt']]
            self.assertGreaterEqual(len(shown), 6)
            self.assertEqual(set(shown), {row['key'] for row in self.module().lesson_prompts(n)})
            guide = render_session(n)
            prompts = re.findall(r'<pre class="spoken-text spoken-fa"[^>]* id="s\d+-prompt-([^"]+)"', guide)
            self.assertEqual(prompts, shown)
            self.assertEqual(guide.count('تغییرات همین جلسه را در مخزن'), 1)
            self.assertNotIn('before-react', guide)

    def test_first_session_copyable_prompts_cover_style_and_temporary_requests(self):
        from guide_layout import render_session
        guide = render_session(1)
        for phrase, target in (
            ('CSS توی همین فایل', 's01-prompt-2'),
            ('[رنگ دلخواه]', 's01-prompt-2'),
            ('Keep the layout tidy on mobile', 's01-prompt-2-en'),
            ('کنار قبلی‌ها به فهرست اضافه کن', 's01-prompt-3'),
            ('با رفرش صفحه فهرست خالی بشه', 's01-prompt-3'),
            ('Empty the list on refresh', 's01-prompt-3-en'),
        ):
            prompt = re.search(r'<pre\b[^>]*\bid="' + target + r'"[^>]*>(.*?)</pre>', guide, re.S)
            self.assertIsNotNone(prompt, target)
            self.assertIn(phrase, prompt[1])
            if target.startswith("s01-prompt-3"):
                self.assertNotIn("localStorage", prompt[1])

    def test_second_session_builds_status_and_search_before_peer_test(self):
        from guide_layout import render_session
        flow = self.module().lesson_flow(2)
        self.assertEqual([activity['id'] for activity in flow[-5:]],
                         ['status', 'search', 'result-count', 'search-letters', 'peer-test'])
        guide = render_session(2)
        status = re.search(r'<pre\b[^>]*\bid="s02-prompt-2"[^>]*>(.*?)</pre>', guide, re.S)
        self.assertIsNotNone(status)
        for label in ('«ثبت‌شده»', '«انجام‌شده»', '«برگردان»', 'موبایل'):
            self.assertIn(label, status[1])
        for target, phrase in (('4', '۲ از ۳ درخواست'), ('5', '«ی» و «ي»')):
            prompt = re.search(r'<pre\b[^>]*\bid="s02-prompt-' + target + r'"[^>]*>(.*?)</pre>', guide, re.S)
            self.assertIsNotNone(prompt, target)
            self.assertIn(phrase, prompt[1])

    def test_third_session_starts_with_student_cloning_before_the_first_prompt(self):
        from guide_layout import render_session
        from prompt_edition import text_of
        setup, first_prompt, *_ = self.module().lesson_flow(3)
        self.assertEqual(setup['id'], 'github-project')
        self.assertTrue(setup['human'])
        self.assertIsNone(setup['prompt'])
        self.assertEqual(first_prompt['prompt'], '1')
        guide = render_session(3)
        self.assertLess(guide.index('id="s03-activity-github-project"'), guide.index('id="s03-prompt-1"'))
        self.assertIn('خودش Clone را بزند', text_of(guide))

    def test_complete_pdf_has_continuous_page_footer_without_losing_links(self):
        from io import BytesIO
        from pypdf import PdfReader,PdfWriter
        from reportlab.pdfgen.canvas import Canvas
        import bundle_session_pdf as mod
        self.assertTrue(hasattr(mod,'number_pages'),'Continuous bundled-page numbering is missing')
        original=BytesIO();c=Canvas(original);c.drawString(40,400,'Keep this content');c.showPage();c.drawString(40,400,'Second');c.save();original.seek(0)
        w=PdfWriter();w.append(PdfReader(original));mod.number_pages(w)
        target=BytesIO();w.write(target);target.seek(0);r=PdfReader(target)
        self.assertIn('Keep this content',r.pages[0].extract_text())
        self.assertIn('PDF 1 / 2',r.pages[0].extract_text())
        self.assertIn('PDF 2 / 2',r.pages[1].extract_text())

if __name__ == '__main__':
    unittest.main()

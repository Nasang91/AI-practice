"""keep.md 6. 문의 — 한 줄 = 테스트 하나. 기대값은 tests/expected/contact.json(원본 출력)."""
from django.core import mail

from .compat import FormSubmission, submission_values
from .fixtures import ExampleDataTestCase
from .page import Screen, node_lines

URL = '/contact-us/'
VALID = {'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com',
         'purpose': 'Question', 'body': 'Do you bake rye bread?'}
LABELS_KEEP = ['Subject', 'Your Name', 'Your Email', 'Purpose', 'Body']  # keep.md 6-1
PURPOSE_KEEP = ['Comment', 'Question', 'Feedback']  # keep.md 6-1
THANKS_KEEP = "Thanks! We've received your message"  # keep.md 6-3
STORED_BEFORE_KEEP = 1  # keep.md 6-4 「지금 1건 있음」
MAIL_KEEP = {'to': ['us@example.com'], 'from': 'you@example.com',
             'subject': 'Contact message from Wagtail Demo site'}  # keep.md 6-5
INVALID_ROWS = [  # (테스트 ID, 설명, 보낼 값)
    ('T-CONTACT-003-FUNC-001', '빈 Subject', {**VALID, 'subject': ''}),
    ('T-CONTACT-003-FUNC-002', '잘못된 이메일', {**VALID, 'your_email': 'not-an-email'}),
    ('T-CONTACT-003-FUNC-003', '빈 Body', {**VALID, 'body': ''}),
    ('T-CONTACT-003-FUNC-004', '목록에 없는 Purpose', {**VALID, 'purpose': 'Hack'}),
    ('T-CONTACT-003-FUNC-005', '모든 칸 빈 값', {}),
]


class ContactTests(ExampleDataTestCase):
    expected_file = 'contact'

    def _form_lines(self, html):
        form = [n for n in Screen(html).region('main').walk() if n.tag == 'form']
        return node_lines(form[0]) if form else None

    # 기능: 문의 양식에 다섯 칸이 있고 모두 필수다(Purpose는 Comment · Question · Feedback 중 선택) · F-CONTACT-001 · T-CONTACT-001-FUNC-001
    def test_form_has_five_required_fields(self):
        lines = self._form_lines(self.client.get(URL).content.decode())
        text = ' '.join(lines)
        for label in LABELS_KEEP:
            with self.subTest(label=label):
                self.assertIn(label, text)
        for option in PURPOSE_KEEP:
            self.assertIn(option, lines)
        self.assertEqual(lines.count('*'), len(LABELS_KEEP), '필수 표시(*) 다섯 개')
        self.expect('form_lines', lines)

    # 기능: 빈 칸이나 잘못된 이메일로 보내면 보내지지 않고 오류가 나온다 · F-CONTACT-003 · F-CONTACT-006 · T-CONTACT-003-FUNC-001~005
    # 🔶 원본 동작: 화면에 오류 글이 나오는 것은 Subject 칸뿐이다(form_page.html:29-35). 다른 칸이 틀리면
    #    양식이 다시 나올 뿐 오류 글이 없다. 지금 동작을 지킨다.
    def test_invalid_input_not_sent(self):
        rows = {}
        for test_id, label, data in INVALID_ROWS:
            with self.subTest(test_id=test_id, case=label):
                before = FormSubmission.objects.count()
                response = self.client.post(URL, data)
                html = response.content.decode()
                self.assertNotIn(THANKS_KEEP, Screen(html).text('main'))  # Then: 감사 화면이 아니다
                self.assertEqual(FormSubmission.objects.count(), before)  # 기록이 늘지 않는다
                self.assertEqual(len(mail.outbox), 0)  # 메일이 나가지 않는다
                rows[test_id] = {'case': label, 'status': response.status_code, 'form_lines': self._form_lines(html)}
        self.expect('invalid_rows', rows)

    # 기능: 올바르게 보내면 감사 화면이 뜬다 · F-CONTACT-002 · T-CONTACT-002-FUNC-001
    def test_valid_submit_shows_thanks(self):
        response = self.client.post(URL, VALID)
        lines = Screen(response.content.decode()).lines('main')
        self.assertEqual(response.status_code, 200)
        self.assertIn(THANKS_KEEP, ' '.join(lines))  # 화면에는 두 문단(Thanks! / We've received …)
        self.expect('thanks_lines', lines)

    # 기능: 보낸 내용이 문의 제출 기록으로 저장된다(지금 1건) · F-CONTACT-004 · T-CONTACT-004-FUNC-001
    def test_submission_is_stored(self):
        before = FormSubmission.objects.count()
        self.assertEqual(before, STORED_BEFORE_KEEP)
        self.client.post(URL, VALID)
        after = FormSubmission.objects.count()
        stored = submission_values(FormSubmission.objects.order_by('-id').first())
        self.assertEqual(after, before + 1)
        self.assertEqual({k: stored.get(k) for k in VALID}, VALID)
        self.expect('stored', {'before': before, 'after': after, 'values': stored})

    # 기능: 이메일이 나간다 — 받는 us@example.com · 보내는 you@example.com · 제목 · F-CONTACT-005 · T-CONTACT-005-FUNC-001
    def test_mail_is_sent(self):
        self.client.post(URL, VALID)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        sent = {'to': message.to, 'from': message.from_email, 'subject': message.subject,
                'body_lines': [line.strip() for line in message.body.splitlines() if line.strip()]}
        for key, value in MAIL_KEEP.items():
            self.assertEqual(sent[key], value)
        self.expect('mail', sent)


class ContactMoreTests(ExampleDataTestCase):
    """체크리스트에만 있던 문의 기능. 기대값은 tests/expected/contact_more.json(원본 출력)."""
    expected_file = 'contact_more'

    # 기능: 문의 제출 ↔ 제출 기록 ↔ 메일 — 한 번의 올바른 제출이 기록 1 + 메일 1을 낳고 내용이 같다 · F-CONTACT-007 · T-CONTACT-007-INT-001
    def test_one_submit_one_record_one_mail(self):
        before = FormSubmission.objects.count()
        self.client.post(URL, VALID)  # When: 올바르게 한 번 보낸다
        stored = submission_values(FormSubmission.objects.order_by('-id').first())
        self.assertEqual(FormSubmission.objects.count(), before + 1)  # Then: 기록 1 · 메일 1
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        for key, value in VALID.items():  # 메일 본문에 저장된 값이 모두 들어 있다
            with self.subTest(field=key):
                self.assertEqual(stored[key], value)
                self.assertIn(value, body)
        self.expect('record_and_mail', {'stored': stored,
                                        'mail_lines': [line.strip() for line in body.splitlines() if line.strip()]})

// Sample customers for the browser test. The published demo starts empty.
export const sample = mockSeed.toString();

function mockSeed(core) {
  let PIN = '';
  const doc = (label, t, c) => {
    const k = document.createElement('canvas'); k.width = 420; k.height = 270; const x = k.getContext('2d');
    x.fillStyle = '#fff'; x.fillRect(0, 0, 420, 270); x.fillStyle = c; x.fillRect(0, 0, 420, 54);
    x.fillStyle = '#fff'; x.font = 'bold 22px sans-serif'; x.fillText(t, 20, 36);
    x.fillStyle = '#e9dfe3'; x.fillRect(20, 76, 96, 120); x.fillStyle = '#d8cbd0'; [[84, 230], [112, 180], [140, 210], [168, 140]].forEach(([y, w]) => x.fillRect(136, y, w, 14));
    x.fillStyle = '#999'; x.font = '16px sans-serif'; x.fillText('SAMPLE DOCUMENT', 20, 246);
    return { label, name: t.toLowerCase().replace(/ /g, '-') + '.png', type: 'image/png', data: k.toDataURL('image/png') };
  };
  const sig = () => { const c = document.createElement('canvas'); c.width = 300; c.height = 100; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 300, 100); x.strokeStyle = '#1d1250'; x.lineWidth = 3; x.beginPath(); x.moveTo(20, 60); for (let i = 0; i < 24; i++) x.lineTo(20 + i * 11, 60 + Math.sin(i * .9) * 22); x.stroke(); return c.toDataURL('image/png'); };
  const ct = 'Sample consent';
  PIN = core.ownerLogin('123456');
  const ra = core.createRequest({ svc: 'college', name: 'Pooja Saini', mobile: '9000000003', note: 'B.A. first year', consent: true, consentText: ct, docs: [doc('10th marksheet', '10th Marksheet', '#2f6f8f'), doc('12th marksheet', '12th Marksheet', '#2f6f8f'), doc('Passport size photo', 'Photo', '#555'), doc('Signature', 'Signature', '#555'), doc('Jan Aadhaar card', 'Jan Aadhaar', '#b5541c')] }), a = ra.id;
  core.ownerAct(PIN, a, 'preview', { rev: ra.request.rev, form: { 'Student name': 'Pooja Saini', 'Course': 'B.A. Part 1', 'Category': 'OBC' } });
  core.custSign(a, '9000000003', ra.key, { rev: core.ownerGet(PIN, a).rev, name: 'Pooja Saini', ok: true, img: sig(), consentText: ct });
  core.custPaid(a, '9000000003', ra.key, '634512987001', null, core.ownerGet(PIN, a).rev);
  core.ownerAct(PIN, a, 'confirmPay', { rev: core.ownerGet(PIN, a).rev }); core.ownerAct(PIN, a, 'submitted', { rev: core.ownerGet(PIN, a).rev, appNo: 'CLG/2026/58841' });
  core.createRequest({ svc: 'pan', name: 'Rahul Meena', mobile: '9000000002', note: 'Name spelling is wrong on PAN', consent: true, consentText: ct, docs: [doc('Aadhaar card', 'Aadhaar', '#b5541c'), doc('Passport size photo', 'Photo', '#555'), doc('Signature', 'Signature', '#555')] });
  const rc = core.createRequest({ svc: 'aadhaar', name: 'Sunita Sharma', mobile: '9000000001', note: 'Address change after shifting house', consent: true, consentText: ct, docs: [doc('Aadhaar card', 'Aadhaar', '#b5541c'), doc('Proof of address (bill or bank passbook)', 'Bank Passbook', '#2f6f8f')] }), c = rc.id;
  core.ownerAct(PIN, c, 'preview', { rev: rc.request.rev, form: { 'Aadhaar number': 'XXXX XXXX 4821', 'Full name': 'Sunita Sharma', 'Father / husband name': 'Ramesh Sharma', 'Date of birth': '12-08-1988', 'New address': 'House 14, Gandhi Nagar, Ward 7', 'Mobile': '9000000001' }, msg: 'Please check the new address carefully.' });
  const ch = core.chatStart({ name: 'Anil Kumar', mobile: '9000000004', text: 'Namaste, is the shop open on Sunday? I need a caste certificate.' });
  core.ownerChatSend(PIN, ch.id, 'Namaste Anil ji. Yes, open 10 am to 2 pm on Sunday. Please bring your Aadhaar and Jan Aadhaar.');
  core.chatSend(ch.id, ch.key, 'Thank you, I will come.');
  // sample last dates and a sample visit booking
  const dd = n => new Date(Date.now() + 330 * 60e3 + n * 864e5).toISOString().slice(0, 10);
  core.ownerSaveDate(PIN, { en: 'Sample: scholarship form last date', hi: 'नमूना: छात्रवृत्ति फॉर्म की आखिरी तारीख', date: dd(3), svc: 'scholarship' });
  core.ownerSaveDate(PIN, { en: 'Sample: college admission form last date', hi: 'नमूना: कॉलेज प्रवेश फॉर्म की आखिरी तारीख', date: dd(12), svc: 'college' });
  try { const sl = core.visitSlots(), day = sl.days[0]; if (day) core.visitBook({ name: 'Kavita Jain', mobile: '9000000005', date: day.date, time: day.slots[0].t, svc: 'income', note: 'Sample booking' }); } catch (e) {}
  const d = new Date();
  core.ownerAddUpdate(PIN, { date: d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'), en: 'Sample notice: the owner can post new form dates and shop timings here.', hi: 'नमूना सूचना: संचालक यहाँ नए फॉर्म की तारीखें और दुकान का समय डाल सकते हैं।' });
  return { id: c, key: rc.key, mobile: '9000000001' };
}

const enquiryForm = document.forms['klax-enquiries'];
const subscriptionForm = document.forms['klax-updates'];
const sheet = enquiryForm.elements.sheet_code;
let catalog = [];

function showSheets() {
  const collection = enquiryForm.elements.collection.value;
  const previous = sheet.value;
  sheet.replaceChildren(new Option('Any sheet', ''));
  for (const item of catalog) {
    if (collection === 'Both collections' || item.collection === collection) {
      sheet.add(new Option(item.name + ' · ' + item.code, item.code));
    }
  }
  if ([...sheet.options].some(option => option.value === previous)) sheet.value = previous;
}
fetch('/api/sheets').then(response => {
  if (!response.ok) throw new Error();
  return response.json();
}).then(items => { catalog = items; showSheets(); }).catch(() => {
  sheet.options[0].text = 'Enter a design code in your message';
});
enquiryForm.elements.collection.addEventListener('change', showSheets);
sheet.addEventListener('focus', showSheets);

for (const form of [enquiryForm, subscriptionForm]) {
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const isEnquiry = form === enquiryForm;
    const status = isEnquiry ? form.querySelector('[role=status]') : document.querySelector('.footerstatus');
    const button = form.querySelector('button[type=submit]') || form.querySelector('button:last-of-type');
    if (button.disabled) return;
    const values = Object.fromEntries(new FormData(form));
    delete values['form-name'];
    button.disabled = true;
    status.textContent = 'Saving…';
    try {
      const response = await fetch(isEnquiry ? '/api/enquiries' : '/api/subscriptions', {
        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(values)
      });
      if (response.status === 422) {
        const error = await response.json();
        const issue = Array.isArray(error.detail) ? error.detail[0] : null;
        status.textContent = issue ? 'Check ' + issue.loc.at(-1).replace('_',' ') + '. ' + issue.msg : error.detail;
        return;
      }
      if (!response.ok) throw new Error();
      const result = await response.json();
      form.reset();
      if (isEnquiry) {
        showSheets();
        form.querySelector('.ctPicked').hidden = true;
        form.elements.message.dispatchEvent(new Event('input'));
      }
      status.textContent = isEnquiry ? 'Enquiry received. Your reference is ' + result.reference + '.' : 'Your request for collection updates has been saved.';
    } catch {
      status.textContent = 'Could not confirm your submission. Your details are still here. Please try again.';
    } finally { button.disabled = false; }
  });
}

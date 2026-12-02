/**
 * Веб-приложение script.google.com.
 * Бот шлёт POST с token, email и formUrl. Скрипт отправляет письмо через Gmail аккаунта,
 * от имени которого развёрнуто приложение.
 *
 * Свойство скрипта SCRIPT_TOKEN должно совпадать с GOOGLE_SCRIPT_TOKEN у бота.
 * Развёртывание: Выполнить как я, доступ — Все.
 */
function doPost(e) {
  var expected = PropertiesService.getScriptProperties().getProperty('SCRIPT_TOKEN');
  var body = {};
  try {
    body = JSON.parse(e.postData && e.postData.contents ? e.postData.contents : '{}');
  } catch (err) {
    return json_({ok: false, error: 'bad json'});
  }
  if (!expected || body.token !== expected) {
    return json_({ok: false, error: 'forbidden'});
  }
  var email = String(body.email || '').trim();
  var formUrl = String(body.formUrl || '').trim();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || formUrl.indexOf('https://') !== 0) {
    return json_({ok: false, error: 'bad request'});
  }
  MailApp.sendEmail({
    to: email,
    subject: 'Итоговое тестирование DataBase Assistant',
    body:
      'Здравствуйте!\n\n' +
      'Ссылка на итоговый тест по теме «Компоненты связи с базами данных. ' +
      'Компоненты визуализации и управления данными»:\n\n' +
      formUrl +
      '\n\nТест содержит 12 вопросов по всем четырём разделам лекции.\n' +
      'Результаты сохраняются в Google Sheets.\n\nУдачи!'
  });
  return json_({ok: true});
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(
    ContentService.MimeType.JSON
  );
}

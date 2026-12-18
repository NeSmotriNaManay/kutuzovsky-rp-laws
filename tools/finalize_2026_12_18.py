"""Record current-to-current differences and refresh source-status guidance."""
import collections
import difflib
import hashlib
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
date = '2026-12-18'
def read(name):
    return (root/name).read_text(encoding='utf-8-sig')
def write(name, text):
    (root/name).write_text(text, encoding='utf-8')
def previous(name):
    return subprocess.check_output(['git', 'show', 'HEAD:'+name], cwd=root).decode('utf-8')

manifest = json.loads(read('current-manifest.json'))
source = Path(manifest['source_directory'])
for f in manifest['files']:
    for base in [source, root/manifest['snapshot']]:
        assert hashlib.sha256((base/f['path']).read_bytes()).hexdigest() == f['sha256'], f['path']
for d in manifest['documents']:
    assert (root/d['path']).is_file() and (root/d['source']).is_file()
rows = [json.loads(x) for x in read('search-current.jsonl').splitlines()]
assert len(rows) == 3088

diffdir = root/'changes/current-2026-12-18'
diffdir.mkdir(exist_ok=True)
changed = []
for d in manifest['documents']:
    name=d['path']
    old=previous(name).splitlines()[7:]
    new=read(name).splitlines()[7:]
    if old!=new:
        diffname=Path(name).stem+'.diff'
        (diffdir/diffname).write_text('\n'.join(difflib.unified_diff(old,new,fromfile='2026-11-20/'+name,tofile=date+'/'+name,lineterm=''))+'\n',encoding='utf-8')
        changed.append((d['title'], diffname))

updates = [
 ('pszh','Как уволить по ПСЖ?','ТК: статья 24 часть 1 сохраняет увольнение по собственному желанию с подтверждаемым уведомлением работодателя. Учитывать части 3–4 о передаче имущества и специальном порядке службы.',['docs/current/law-ТК.md']),
 ('transfer','Как оформить перевод?','ТК: статья 23 пункт 5, статья 61 части 2–5. Нужно согласие компетентных руководителей обеих организаций; должность автоматически не сохраняется. Дополнительно ПГО 2.8 ограничивает переводы силовыми структурами, кроме сотрудников СК; есть исключение с одобрением Премьер-министра.',['docs/current/law-ТК.md','docs/current/rules-11.md']),
 ('regional-fsb','Может ли ФСБ отрабатывать региональные нарушения?','ПГО 4.2: отработка по региональным нарушениям при запросе старшего состава МВД/ГИБДД, при недостатке региональных правоохранителей на массовых беспорядках либо иных веских IC причинах. Запрос через департамент должен уточнять место и цель помощи. Не выводить общее разрешение из одного наличия федеральной статьи.',['docs/current/rules-11.md']),
 ('appeal-channel','Куда подавать жалобу, если репорт недоступен?','ОПП 7.9 в новом снимке указывает раздел «Поддержка» в личном кабинете Majestic ID. Прежний совет о форуме по этому пункту устарел.',['docs/current/rules-1.md']),
 ('armor-swap','Можно ли снять бронежилет при ограблении?','ПОП 1.13 разрешает срез только надетого бронежилета. ОПП 6.32 содержит исключение «свап». Это не безусловное разрешение любых сопутствующих нарушений; оценивать момент и действия по полному контексту.',['docs/current/rules-5.md','docs/current/rules-1.md']),
 ('ties','Нужно ли снять стяжки после ограбления?','ПОП 2.5 запрещает оставлять жертву в стяжках, мешке, веревке или скотче. Исключения: тяжелораненый при дальнейшем взаимодействии; ограбление во время похищения; похищение после выкупа от госслужащих с передачей заложников им.',['docs/current/rules-5.md']),
 ('base-limit-conflict','Какой лимит участников нападения на армию?','Новый сырой источник указывает 100 криминальных участников. Ранее пользователь явно установил 80. Это расхождение, а не автоматическая отмена поправки: сохранять приоритет AMENDMENTS.md и обозначать конфликт. Для Форта проверять его отдельные правила и прежнюю поправку 50/80.',['docs/current/rules-5353.md','AMENDMENTS.md']),
 ('sk-deadline','Срок принятия документов СК?','Применять 48 часов по явной поправке пользователя. ПГО 9.9 приложения по-прежнему содержит 24 часа; сохранять это расхождение.',['docs/current/rules-11.md','AMENDMENTS.md']),
]
faq=json.loads(read('faq-index.json'))
ids={x[0] for x in updates}
old_entries=[x for x in faq['entries'] if x['id'] not in ids]
for e in old_entries:
    e['review_status']='Историческая справка: после полного обновления 18.12.2026 требуется сверка конкретной нормы в docs/current перед использованием ответа.'
    e['requires_source_verification']=True
entries=[dict(id=i,question=q,keywords=q,answer=a,sources=s,review_status='Сверено с локальным снимком 18.12.2026; не live-проверка официального источника',requires_source_verification=False) for i,q,a,s in updates]
faq.update(updated=date,entries=entries+old_entries)
write('faq-index.json',json.dumps(faq,ensure_ascii=False,indent=2)+'\n')
faqtext='# Частые вопросы: обновление 18.12.2026\n\nПолные нормы: docs/current. Явные поправки: AMENDMENTS.md. Импорт не подтверждает вступление норм в силу.\n\n'
for e in entries:
    faqtext+='## '+e['question']+'\n\n'+e['answer']+'\n\nИсточники: '+', '.join('['+Path(s).name+']('+s+')' for s in e['sources'])+'\n\n'
faqtext+='## Остальные прежние ответы\n\n[FAQ до обновления](sources/previous-generated/2026-12-18-FAQ.md) сохранён как история. Прежние поисковые карточки оставлены в faq-index.json с обязательной проверкой исходной нормы: полный снимок содержит массовые текстовые изменения, и старые ответы нельзя автоматически считать актуальными.\n'
write('FAQ.md',faqtext)
notice='## Обновление 18.12.2026\n\nОсновной рабочий снимок полностью обновлён из server_103_Kutuzovskiy: 54 файла, 45 документов, 3088 поисковых записей. Читать docs/current и AMENDMENTS.md. Сравнение с предыдущей рабочей базой: changes/2026-12-18-current.md. FAQ обновлён; неперепроверенные прежние ответы помечены историческими и требуют проверки исходной нормы. ПГО 9.9 остаётся 48 часов по поправке пользователя. Новый источник указывает 100 участников нападения на армию против прежней явной поправки 80: сохранять конфликт и приоритет поправки. Дата импорта не является датой вступления норм в силу.\n\n'
for name in ['README.md','AGENTS.md','CHAT-START.md']:
    write(name,notice+read(name))
parent=root.parent/'AGENTS.md'
parent.write_text(notice.replace('docs/current','kutuzovsky-rp-laws/docs/current').replace('changes/2026-12-18-current.md','kutuzovsky-rp-laws/changes/2026-12-18-current.md')+parent.read_text(encoding='utf-8'),encoding='utf-8')
report='# Обновление базы 18.12.2026\n\nИмпортированы и проверены по SHA-256 все 54 файла выбранного сервера. 45 документов норм; 3088 записей поиска. Приложение не изменялось, другие серверы не импортировались.\n\nПредыдущие снимки и FAQ сохранены. Дата импорта не доказывает официальное вступление в силу. Массовое удаление повторяющихся заголовков, изменения разметки и разбивки на записи не следует считать отдельными изменениями права.\n\n## Сравнение с предыдущей рабочей редакцией\n\n'
report+='\n'.join('- ['+t+'](current-2026-12-18/'+n+')' for t,n in changed)
report+='\n\nПолная сверка записей: [JSON](2026-12-18-entry-changes.json); предварительная фильтрация повторяющихся заголовков: [JSON](2026-12-18-content-changes.json). Оба списка являются текстовыми, не юридическим перечнем поправок. Изменения названий глав могут отображаться как удаление и добавление записи.\n\n## Проверенные ориентиры и ограничения\n\n'
report+='\n\n'.join('### '+q+'\n\n'+a for _,q,a,_ in updates)
report+='\n\nПК содержит новые статьи 2.10 и 2.11 главы II о специальных процедурах задержания; прежние памятки по процессуальным действиям требуют сверки с полным новым текстом. Остальные неперепроверенные карточки FAQ явно помечены, исходные ответы сохранены в истории.\n'
write('changes/2026-12-18-current.md',report)
print(json.dumps({'verified_files':len(manifest['files']),'documents':len(manifest['documents']),'search_rows':len(rows),'text_changed_documents':len(changed),'reviewed_faq':len(entries),'historical_faq':len(old_entries)}))

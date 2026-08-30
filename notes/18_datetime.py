from datetime import datetime, timedelta, timezone

tz = timezone(timedelta())
now = datetime.now(tz=tz.utc)
date = datetime(2012, 6, 20)

# Formattare data
formatted_now = now.strftime("%d/%m/%Y")
formatted_now = now.strftime("%A %d-%B %Y")

# Aggiungere giorni/ore/minuti alla data
nuova_data = date + timedelta(days=30, hours=30, minutes=20)

print(formatted_now)

data = datetime.now()
inizio_anno = datetime(data.year, 1, 1)
secondi_trascorsi = (data - inizio_anno).total_seconds()

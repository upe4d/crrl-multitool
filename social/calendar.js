// Календарь формируется на устройстве только из отобранных строк.
const utf8=new TextEncoder();
const escapeText=value=>String(value??'').replace(/[\u0000-\u001f\u007f]/g,' ').replace(/[\\,;]/g,'\\$&');
const instant=date=>date.toISOString().replaceAll(/[-:]/g,'').slice(0,15)+'Z';
const day=value=>value.replaceAll('-','');
function fold(line){
  let bytes=0,part='',lines=[];
  for(const char of line){
    const len=utf8.encode(char).length;
    if(bytes+len>75){
      lines.push(part);
      part=' ';bytes=1;
    }
    part+=char;bytes+=len;
  }
  lines.push(part);
  return lines.join('\r\n');
}

export function calendarText(rows){
  const result=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Multitool//Social//RU','CALSCALE:GREGORIAN'];
  const stamp=instant(new Date()),seen=new Set();
  for(const row of rows){
    if(!/^https:\/\/[^\s\x00-\x1f]+$/.test(row.url))continue;
    const id=escapeText(row.url+'#'+(row.startDay||row.date));
    if(seen.has(id))continue;
    seen.add(id);
    const event=['BEGIN:VEVENT','UID:'+id,'DTSTAMP:'+stamp,'SUMMARY:'+escapeText(row.text),'URL:'+row.url];
    if(row.startDay){
      // Для события на весь день в ICS конец указывает на следующие сутки.
      const stop=new Date(row.endDay+'T00:00:00Z');
      stop.setUTCDate(stop.getUTCDate()+1);
      event.push('DTSTART;VALUE=DATE:'+day(row.startDay),'DTEND;VALUE=DATE:'+day(stop.toISOString().slice(0,10)));
    }else{
      event.push('DTSTART:'+instant(new Date(row.date)));
      if(row.endDate&&Date.parse(row.endDate)>Date.parse(row.date))event.push('DTEND:'+instant(new Date(row.endDate)));
    }
    if(row.place||row.arena||row.online)event.push('LOCATION:'+escapeText(row.place||row.arena||'Онлайн'));
    result.push(...event,'END:VEVENT');
  }
  result.push('END:VCALENDAR');
  return result.map(fold).join('\r\n')+'\r\n';
}

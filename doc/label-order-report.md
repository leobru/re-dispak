# Длины диапазонов меток

Анализ отслеживаемых Git файлов `*.be` командой `python3 label-order.py ФАЙЛ`.
Учитываются только метки при `КОНД`, начинающиеся с буквы (включая кириллицу). Остальные объявления исключены из последовательности.
Каждая метка диапазона объявлена строго после первой ссылки на неё. Константа без ссылок или с первой ссылкой в строке объявления либо позже прерывает диапазон.
Порог — 2 метки (значение по умолчанию). Диапазоны максимальные и непрерывные в отобранной последовательности; первые ссылки строго возрастают.
Поиск текстовый, без раскрытия макросов. Между отобранными объявлениями могут находиться другие карты; возможность замены на литералы проверяет `label-literals.py`.

- Всего файлов: 153.
- Успешно обработано: 147.
- Ошибок разбора: 6.
- Файлов с диапазонами: 100.
- Найдено диапазонов: 642.
- Меток в найденных диапазонах: 2149.
- Максимальная длина: 52.

Полный список диапазонов, их длин и строк исходника: [label-order-ranges.tsv](label-order-ranges.tsv). Номера строк десятичные.

## Самые длинные диапазоны

| Файл | Первая метка | Последняя метка | Длина | Строки объявлений |
|---|---|---|---:|---|
| [src/nakzad.be](../src/nakzad.be#L1512) | `D03756` | `D04042` | 52 | 1512–1563 |
| [src/sbor80.be](../src/sbor80.be#L1101) | `D01633` | `D01705` | 43 | 1101–1143 |
| [src/sp015.be](../src/sp015.be#L765) | `D00602` | `D00637` | 30 | 765–798 |
| [src/koka.be](../src/koka.be#L582) | `D00655` | `ТИЗ` | 29 | 582–618 |
| [src/serp.be](../src/serp.be#L3769) | `D04341` | `D04375` | 29 | 3769–3797 |
| [src/nakzad.be](../src/nakzad.be#L1485) | `D03724` | `D03761` | 27 | 1485–1511 |
| [src/gen.be](../src/gen.be#L2255) | `D73017` | `D73045` | 23 | 2255–2277 |
| [src/sp016.be](../src/sp016.be#L755) | `D00606` | `D00626` | 17 | 755–771 |
| [src/siprog.be](../src/siprog.be#L1528) | `ТАВОСТ` | `D02034` | 16 | 1528–1543 |
| [src/trakh.be](../src/trakh.be#L1002) | `D67105` | `D67123` | 14 | 1002–1017 |
| [src/pgs.be](../src/pgs.be#L1394) | `Ц0` | `ПСК` | 12 | 1394–1414 |
| [src/konfus.be](../src/konfus.be#L604) | `е17dw` | `масмл8` | 11 | 604–731 |
| [src/gen.be](../src/gen.be#L2231) | `D72767` | `D73000` | 10 | 2231–2240 |
| [src/ritm.be](../src/ritm.be#L3969) | `D04440` | `D04451` | 10 | 3969–3978 |
| [src/ekvvod.be](../src/ekvvod.be#L1296) | `КЭК2` | `D11272` | 9 | 1296–1304 |
| [src/osa.be](../src/osa.be#L2976) | `D43047` | `D43066` | 9 | 2976–2991 |
| [src/serp2.be](../src/serp2.be#L611) | `D05571` | `D05652` | 9 | 611–689 |
| [src/budget.be](../src/budget.be#L41) | `Е31Е1` | `УСТVDT` | 8 | 41–335 |
| [src/serp5.be](../src/serp5.be#L341) | `зн1741` | `D06551` | 8 | 341–603 |
| [src/vydins.be](../src/vydins.be#L2180) | `Д48` | `о2п1` | 8 | 2180–2304 |
| [src/avrasp.be](../src/avrasp.be#L1399) | `КРК1` | `КРМР` | 7 | 1399–1405 |
| [src/budget.be](../src/budget.be#L2158) | `D02361` | `ТИСЧРП` | 7 | 2158–2676 |
| [src/gens1.be](../src/gens1.be#L1602) | `млдмск` | `I48Е47` | 7 | 1602–1608 |
| [src/kanal.be](../src/kanal.be#L1325) | `ДТ` | `ВСЛСВ` | 7 | 1325–1331 |
| [src/koka.be](../src/koka.be#L570) | `Е48П33` | `П30` | 7 | 570–578 |
| [src/pgs.be](../src/pgs.be#L1461) | `СКП` | `БЩ` | 7 | 1461–1472 |
| [src/ritm.be](../src/ritm.be#L143) | `D00100` | `D00140` | 7 | 143–200 |
| [src/serp.be](../src/serp.be#L1964) | `вбоб` | `D02612` | 7 | 1964–2275 |
| [src/siprog.be](../src/siprog.be#L601) | `E31E1` | `KЛЮЧAP` | 7 | 601–625 |
| [src/diski.be](../src/diski.be#L241) | `дготк7` | `адтпро` | 6 | 241–2121 |

## Распределение по длинам

| Длина | Число диапазонов |
|---:|---:|
| 2 | 315 |
| 3 | 168 |
| 4 | 86 |
| 5 | 30 |
| 6 | 14 |
| 7 | 9 |
| 8 | 3 |
| 9 | 3 |
| 10 | 2 |
| 11 | 1 |
| 12 | 1 |
| 14 | 1 |
| 16 | 1 |
| 17 | 1 |
| 23 | 1 |
| 27 | 1 |
| 29 | 2 |
| 30 | 1 |
| 43 | 1 |
| 52 | 1 |

## По файлам

| Файл | Диапазонов | Меток в диапазонах | Максимальная длина |
|---|---:|---:|---:|
| [src/arfa.be](../src/arfa.be) | 0 | 0 | 0 |
| [src/arkhin.be](../src/arkhin.be) | 1 | 3 | 3 |
| [src/avmd.be](../src/avmd.be) | 11 | 29 | 4 |
| [src/avml.be](../src/avml.be) | 8 | 22 | 4 |
| [src/avrasp.be](../src/avrasp.be) | 8 | 28 | 7 |
| [src/bac.be](../src/bac.be) | 9 | 26 | 4 |
| [src/benson.be](../src/benson.be) | 0 | 0 | 0 |
| [src/boek1.be](../src/boek1.be) | 1 | 2 | 2 |
| [src/bonbot.be](../src/bonbot.be) | 4 | 13 | 4 |
| [src/bop.be](../src/bop.be) | 1 | 2 | 2 |
| [src/bop1.be](../src/bop1.be) | 4 | 11 | 5 |
| [src/bop2.be](../src/bop2.be) | 0 | 0 | 0 |
| [src/budget.be](../src/budget.be) | 15 | 56 | 8 |
| [src/cirkul.be](../src/cirkul.be) | 2 | 5 | 3 |
| [src/clock.be](../src/clock.be) | 3 | 6 | 2 |
| [src/consul.be](../src/consul.be) | 2 | 7 | 5 |
| [src/diski.be](../src/diski.be) | 1 | 6 | 6 |
| [src/disp70.be](../src/disp70.be) | 0 | 0 | 0 |
| [src/dmlmb.be](../src/dmlmb.be) | 1 | 2 | 2 |
| [src/dnepr.be](../src/dnepr.be) | 21 | 56 | 6 |
| [src/doprez.be](../src/doprez.be) | 2 | 7 | 5 |
| [src/dudka.be](../src/dudka.be) | 3 | 8 | 3 |
| [src/e60.be](../src/e60.be) | 0 | 0 | 0 |
| [src/e60d.be](../src/e60d.be) | 2 | 8 | 6 |
| [src/e64.be](../src/e64.be) | 6 | 15 | 3 |
| [src/e71tk.be](../src/e71tk.be) | 0 | 0 | 0 |
| [src/ek2.be](../src/ek2.be) | 1 | 2 | 2 |
| [src/ek3.be](../src/ek3.be) | 0 | 0 | 0 |
| [src/ek4.be](../src/ek4.be) | 1 | 2 | 2 |
| [src/ek5.be](../src/ek5.be) | 0 | 0 | 0 |
| [src/ek6.be](../src/ek6.be) | 2 | 4 | 2 |
| [src/ek7.be](../src/ek7.be) | 0 | 0 | 0 |
| [src/ekgdr.be](../src/ekgdr.be) | 10 | 23 | 3 |
| [src/eko.be](../src/eko.be) | 0 | 0 | 0 |
| [src/ekst.be](../src/ekst.be) | 2 | 5 | 3 |
| [src/ekvvod.be](../src/ekvvod.be) | 3 | 13 | 9 |
| [src/esml.be](../src/esml.be) | 2 | 8 | 4 |
| [src/espi80.be](../src/espi80.be) | 1 | 3 | 3 |
| [src/espl.be](../src/espl.be) | 1 | 3 | 3 |
| [src/esuvvk.be](../src/esuvvk.be) | 0 | 0 | 0 |
| [src/fmt.be](../src/fmt.be) | 0 | 0 | 0 |
| [src/gen.be](../src/gen.be) | 17 | 76 | 23 |
| [src/gens.be](../src/gens.be) | 24 | 59 | 4 |
| [src/gens1.be](../src/gens1.be) | 11 | 38 | 7 |
| [src/gens2.be](../src/gens2.be) | 5 | 14 | 4 |
| [src/gnus.be](../src/gnus.be) | 0 | 0 | 0 |
| [src/gp2.be](../src/gp2.be) | 0 | 0 | 0 |
| [src/gp3.be](../src/gp3.be) | 0 | 0 | 0 |
| [src/gp4.be](../src/gp4.be) | 5 | 12 | 3 |
| [src/gruppa.be](../src/gruppa.be) | 0 | 0 | 0 |
| [src/inserp.be](../src/inserp.be) | 0 | 0 | 0 |
| [src/io.be](../src/io.be) | 0 | 0 | 0 |
| [src/janus.be](../src/janus.be) | 1 | 2 | 2 |
| [src/kachka.be](../src/kachka.be) | 0 | 0 | 0 |
| [src/kanal.be](../src/kanal.be) | 7 | 24 | 7 |
| [src/kch.be](../src/kch.be) | 2 | 6 | 4 |
| [src/khlam.be](../src/khlam.be) | 0 | 0 | 0 |
| [src/kit.be](../src/kit.be) | 0 | 0 | 0 |
| [src/koka.be](../src/koka.be) | 7 | 49 | 29 |
| [src/komar.be](../src/komar.be) | 6 | 15 | 3 |
| [src/konfus.be](../src/konfus.be) | 5 | 25 | 11 |
| [src/konvoy.be](../src/konvoy.be) | 0 | 0 | 0 |
| [src/metki.be](../src/metki.be) | 18 | 43 | 4 |
| [src/mott.be](../src/mott.be) | 11 | 24 | 3 |
| [src/nakopl.be](../src/nakopl.be) | 0 | 0 | 0 |
| [src/nakzad.be](../src/nakzad.be) | 3 | 81 | 52 |
| [src/nereza.be](../src/nereza.be) | 0 | 0 | 0 |
| [src/nerot.be](../src/nerot.be) | 3 | 6 | 2 |
| [src/nombob.be](../src/nombob.be) | 10 | 25 | 4 |
| [src/nrkod.be](../src/nrkod.be) | 4 | 17 | 5 |
| [src/nrot.be](../src/nrot.be) | 1 | 3 | 3 |
| [src/obraz.be](../src/obraz.be) | 0 | 0 | 0 |
| [src/osa.be](../src/osa.be) | 12 | 39 | 9 |
| [src/osaner.be](../src/osaner.be) | 2 | 6 | 4 |
| [src/ovd.be](../src/ovd.be) | 11 | 32 | 5 |
| [src/pechat.be](../src/pechat.be) | 3 | 11 | 6 |
| [src/perekh.be](../src/perekh.be) | 25 | 72 | 6 |
| [src/pgs.be](../src/pgs.be) | 24 | 80 | 12 |
| [src/pibesm.be](../src/pibesm.be) | 0 | 0 | 0 |
| [src/pk.be](../src/pk.be) | 0 | 0 | 0 |
| [src/plan.be](../src/plan.be) | 1 | 3 | 3 |
| [src/plan2.be](../src/plan2.be) | 0 | 0 | 0 |
| [src/plbesm.be](../src/plbesm.be) | 1 | 2 | 2 |
| [src/prik1.be](../src/prik1.be) | 2 | 7 | 5 |
| [src/prik2.be](../src/prik2.be) | 2 | 7 | 4 |
| [src/prik3.be](../src/prik3.be) | 5 | 12 | 3 |
| [src/prik5.be](../src/prik5.be) | 2 | 6 | 4 |
| [src/prik6.be](../src/prik6.be) | 5 | 14 | 4 |
| [src/prik7.be](../src/prik7.be) | 3 | 9 | 4 |
| [src/prik8.be](../src/prik8.be) | 0 | 0 | 0 |
| [src/prikaz.be](../src/prikaz.be) | 7 | 17 | 4 |
| [src/priskv.be](../src/priskv.be) | 6 | 17 | 4 |
| [src/proarx.be](../src/proarx.be) | 3 | 11 | 6 |
| [src/proces.be](../src/proces.be) | 5 | 13 | 3 |
| [src/prorok.be](../src/prorok.be) | 2 | 4 | 2 |
| [src/puskach.be](../src/puskach.be) | 3 | 7 | 3 |
| [src/ra.be](../src/ra.be) | 1 | 3 | 3 |
| [src/resurs.be](../src/resurs.be) | 5 | 12 | 3 |
| [src/rezarkh.be](../src/rezarkh.be) | 3 | 8 | 4 |
| [src/ritm.be](../src/ritm.be) | 18 | 73 | 10 |
| [src/robot.be](../src/robot.be) | 5 | 13 | 5 |
| [src/rpipl.be](../src/rpipl.be) | 0 | 0 | 0 |
| [src/rukava.be](../src/rukava.be) | 0 | 0 | 0 |
| [src/rvs.be](../src/rvs.be) | 0 | 0 | 0 |
| [src/sbor80.be](../src/sbor80.be) | 1 | 43 | 43 |
| [src/serp.be](../src/serp.be) | 36 | 142 | 29 |
| [src/serp2.be](../src/serp2.be) | 13 | 45 | 9 |
| [src/serp3.be](../src/serp3.be) | 7 | 17 | 4 |
| [src/serp4.be](../src/serp4.be) | 0 | 0 | 0 |
| [src/serp5.be](../src/serp5.be) | 15 | 46 | 8 |
| [src/siprog.be](../src/siprog.be) | 12 | 52 | 16 |
| [src/skor1.be](../src/skor1.be) | 1 | 3 | 3 |
| [src/skor2.be](../src/skor2.be) | 2 | 4 | 2 |
| [src/slojka.be](../src/slojka.be) | 13 | 45 | 6 |
| [src/sme.be](../src/sme.be) | 1 | 3 | 3 |
| [src/smena1.be](../src/smena1.be) | 0 | 0 | 0 |
| [src/smena2.be](../src/smena2.be) | 0 | 0 | 0 |
| [src/smena3.be](../src/smena3.be) | 0 | 0 | 0 |
| [src/sostav.be](../src/sostav.be) | 0 | 0 | 0 |
| [src/sp001.be](../src/sp001.be) | 7 | 18 | 5 |
| [src/sp015.be](../src/sp015.be) | 8 | 48 | 30 |
| [src/sp016.be](../src/sp016.be) | 7 | 35 | 17 |
| [src/spe66.be](../src/spe66.be) | 0 | 0 | 0 |
| [src/spoe67.be](../src/spoe67.be) | 0 | 0 | 0 |
| [src/stat1s.be](../src/stat1s.be) | 5 | 14 | 4 |
| [src/stat2s.be](../src/stat2s.be) | 2 | 5 | 3 |
| [src/svyaz.be](../src/svyaz.be) | 3 | 6 | 2 |
| [src/svyaz7.be](../src/svyaz7.be) | 9 | 20 | 3 |
| [src/term.be](../src/term.be) | 0 | 0 | 0 |
| [src/termas.be](../src/termas.be) | 0 | 0 | 0 |
| [src/trakh.be](../src/trakh.be) | 3 | 18 | 14 |
| [src/trubka.be](../src/trubka.be) | 5 | 11 | 3 |
| [src/tupr.be](../src/tupr.be) | 1 | 2 | 2 |
| [src/uchet.be](../src/uchet.be) | 3 | 6 | 2 |
| [src/ukachka.be](../src/ukachka.be) | 0 | 0 | 0 |
| [src/upryach.be](../src/upryach.be) | 1 | 2 | 2 |
| [src/ustsnya.be](../src/ustsnya.be) | 3 | 10 | 4 |
| [src/v1k.be](../src/v1k.be) | 9 | 24 | 3 |
| [src/v3v4.be](../src/v3v4.be) | 6 | 16 | 4 |
| [src/v6v7.be](../src/v6v7.be) | 6 | 14 | 3 |
| [src/vektor.be](../src/vektor.be) | 0 | 0 | 0 |
| [src/visp.be](../src/visp.be) | 0 | 0 | 0 |
| [src/vydach1.be](../src/vydach1.be) | 0 | 0 | 0 |
| [src/vydins.be](../src/vydins.be) | 30 | 100 | 8 |
| [src/vyzovd.be](../src/vyzovd.be) | 9 | 28 | 5 |
| [src/vzu.be](../src/vzu.be) | 0 | 0 | 0 |
| [src/zhurnal.be](../src/zhurnal.be) | 0 | 0 | 0 |

## Ошибки разбора

Для этих файлов скрипт завершился с ошибкой; диапазоны для них не получены.

- `src/gidra.be`: `src/gidra.be: строка 1260: повторная метка D77310`
- `src/gp1.be`: `src/gp1.be: строка 108: повторная метка КУСГП`
- `src/kz.be`: `src/kz.be: строка 352: повторная метка КЛ`
- `src/kz1.be`: `src/kz1.be: строка 1839: повторная метка КВД`
- `src/pchkz.be`: `src/pchkz.be: строка 989: повторная метка ВЕ`
- `src/prik4.be`: `src/prik4.be: строка 624: повторная метка ТГОД`

# Survey Instrument — Ukrainian Original with English Translation

Instrument: **“Урегулювання конфліктних ситуацій”** (English: *Conflict Resolution Survey*). Administered online in Ukrainian, 2025-02; 479 valid responses.

Each item below shows the Ukrainian question as administered (from the codebook `original_name`), a faithful English translation, and the response options in Ukrainian with their English labels. Item numbers correspond to survey columns 1–20 (column 0 is the auto-recorded timestamp and is not a question).

## Q1. `discrimination_experienced`

- **Type:** Binary
- **Ukrainian (original):** Чи відчували Ви утиски від будь-якого учасника освітнього процесу впродовж навчання в Університеті?
- **English (translation):** Did you experience harassment/discrimination from any participant in the educational process during your studies at the University?

**Response options:**

| Ukrainian | English | Code |
|---|---|---|
| Так | Yes | 1 |
| Ні | No | 0 |

## Q2. `discrimination_type`

- **Type:** Multiple response (select all that apply)
- **Conditional on:** discrimination_experienced
- **Ukrainian (original):** Якщо Ви відчували утиски впродовж навчання в Університеті, то за якими  ознаками?
- **English (translation):** If you experienced harassment during your studies at the University, on what grounds?

**Response options *(select all that apply)*:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Стать | gender | 1 |
| 2 | Вік | age | 2 |
| 3 | Політичні, релігійні та інші переконання | beliefs | 3 |
| 4 | Стан здоров'я | health | 4 |
| 5 | Майновий стан | economic | 5 |
| 6 | Місце проживання | residence | 6 |
| 7 | Інші ознаки | other | 99 |

## Q3. `discrimination_form`

- **Type:** Multiple response (select all that apply)
- **Conditional on:** discrimination_experienced
- **Ukrainian (original):** Якщо  утиск мав місце, то яких форм він набував?
- **English (translation):** If harassment occurred, what forms did it take?

**Response options *(select all that apply)*:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Словесних образ, коментарів або натяків, спрямованих на приниження гідності людини | verbal abuse | 1 |
| 2 | Ігнорування, ізоляції | isolation | 2 |
| 3 | Образливих сексистських, гомофобних, антисемітських тощо жартів, анекдотів | offensive jokes | 3 |

## Q4. `sexual_harassment`

- **Type:** Binary
- **Ukrainian (original):** Чи зустрічалися Ви в межах Університету із сексуальними домаганнями від будь-якого учасника освітнього процесу?
- **English (translation):** Did you encounter sexual harassment from any participant in the educational process within the University?

**Response options:**

| Ukrainian | English | Code |
|---|---|---|
| Так | Yes | 1 |
| Ні | No | 0 |

## Q5. `mediator_consulted`

- **Type:** Binary
- **Conditional on:** discrimination_experienced, sexual_harassment
- **Ukrainian (original):** Якщо мали місце утиски (дискримінація) або сексуальні домагання, чи зверталися Ви до посередників (медіаторів) для створення взаємодії і комунікації, аналізу та розв'язання  конфліктної ситуації?
- **English (translation):** If harassment (discrimination) or sexual harassment occurred, did you turn to mediators to build interaction and communication and to analyze and resolve the conflict situation?

**Response options:**

| Ukrainian | English | Code |
|---|---|---|
| Так | Yes | 1 |
| Ні | No | 0 |

## Q6. `help_source`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Від кого Ви б очікували на допомогу при вирішенні конфліктної ситуації?
- **English (translation):** From whom would you expect help in resolving a conflict situation?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Старости групи, однолітків, одногрупників | peers | 1 |
| 2 | Куратора групи | curator | 2 |
| 3 | Батьків чи рідних | family | 3 |
| 4 | Декана факультету | dean | 4 |
| 5 | Проректора | vice rector | 5 |
| 6 | Представників студентського самоврядування | student government | 6 |
| 7 | Викладачів, яким Ви довіряєте | trusted faculty | 7 |
| 8 | Правоохоронних органів | law enforcement | 8 |
| 9 | Намагався б розв'язати конфлікт без сторонньої допомоги, самостійно | self resolution | 9 |
| 10 | Завідувача кафедри | department head | 10 |
| 11 | Ректора Університету | rector | 11 |

## Q7. `help_received`

- **Type:** Binary
- **Ukrainian (original):** Якщо Ви зверталися зі скаргами щодо порушення Ваших прав, чи була надана  допомога?
- **English (translation):** If you filed complaints about violations of your rights, was help provided?

**Response options:**

| Ukrainian | English | Code |
|---|---|---|
| Так | Yes | 1 |
| Ні | No | 0 |

## Q8. `support_type`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Що, на Вашу думку, є підтримкою під час виникнення конфліктних ситуацій із сексуальних домагань, дискримінації та корупції?
- **English (translation):** In your opinion, what constitutes support when conflict situations involving sexual harassment, discrimination, or corruption arise?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Юридична обізнаність | legal awareness | 1 |
| 2 | Згуртованість студентів | student solidarity | 2 |
| 3 | Підтримка батьків | parental support | 3 |
| 4 | Підтримка викладачів та інших працівників | faculty support | 4 |
| 5 | Підтримка інших осіб та інституцій | other support | 5 |

## Q9. `prevention_measures`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Які заходи, на Вашу думку, сприятимуть запобіганню та розв'язанню конфліктних ситуацій:
- **English (translation):** Which measures, in your opinion, would help to prevent and resolve conflict situations?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Групові тренінги | group training | 1 |
| 2 | Звернення до правоохоронних органів | law enforcement | 2 |
| 3 | Звернення за допомогою до психолога | psychological help | 3 |
| 4 | Втручання третіх (незацікавлених) осіб | third party | 4 |

## Q10. `corruption_definition`

- **Type:** Multiple response (select all that apply)
- **Ukrainian (original):** Які дії, на Вашу думку, є корупційними? (можливо обрати декілька варіантів відповідей)
- **English (translation):** Which actions, in your opinion, are corrupt? (multiple answers allowed)

**Response options *(select all that apply)*:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Хабарництво | bribery | 1 |
| 2 | Зловживання службовим становищем в особистих цілях | abuse of power | 2 |
| 3 | Здирництво (вимагання певних дій, бездіяльність) | extortion | 3 |
| 4 | Кумівство та фаворитизм | nepotism | 4 |
| 5 | Дарування подарунків | gift giving | 5 |

## Q11. `corruption_justified`

- **Type:** Binary
- **Ukrainian (original):** Чи вважаєте Ви, що іноді корупція є виправданою?
- **English (translation):** Do you believe that corruption is sometimes justified?

**Response options:**

| Ukrainian | English | Code |
|---|---|---|
| Корупція не виправдовує жодних обставин | Corruption is not justified under any circumstances | 0 |
| У певних випадках  корупція є засобом, що виправдовує мету | In certain cases corruption is a means that justifies the end | 1 |

## Q12. `corruption_association`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Із чим у Вас асоціюється поняття корупції у закладах вищої освіти:
- **English (translation):** What do you associate the concept of corruption in higher education institutions with?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Підготовка некваліфікованих фахівців | unqualified graduates | 1 |
| 2 | Швидкий та відносно простий спосіб вирішення проблем | quick solution | 2 |
| 3 | Прояв нахабства викладачів | faculty impudence | 3 |
| 4 | Корупція – невід'ємна частина освітнього процесу | integral part | 4 |
| 5 | Традиційна форма (ритуал) подяки | gratitude ritual | 5 |
| 6 | Спосіб підвищення добробуту викладачів (зокрема, представників деканату, ректорату та інших управлінських щаблів вищої освіти) | faculty welfare | 6 |

## Q13. `corruption_timing`

- **Type:** Ordinal
- **Ukrainian (original):** Якщо у Вас був особистий досвід або Вам відомі прояви корупції в Університеті, вкажіть період, упродовж якого це сталося.
- **English (translation):** If you have had personal experience of, or are aware of, manifestations of corruption at the University, indicate the period during which this occurred.

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Вірогідність проявів корупції в Університеті майже неможлива. | almost impossible | 0 |
| 2 | Прояв корупції, про який мені відомо, відбувся тільки один раз протягом останніх трьох років. | once 3years | 1 |
| 3 | Мені відомий випадок прояву корупції, який стався протягом поточного року. | current year | 2 |

## Q14. `corruption_context`

- **Type:** Multiple response (select all that apply)
- **Ukrainian (original):** Якщо у Вас був особистий досвід або Вам відомі прояви корупції в Університеті, то найбільш вони поширені: (можливо обрати декілька відповідей)
- **English (translation):** If you have had personal experience of, or are aware of, manifestations of corruption at the University, they are most widespread: (multiple answers allowed)

**Response options *(select all that apply)*:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Під час екзаменаційної сесії, дострокового складання сесії | exams | 1 |
| 2 | При вступі до Університету | admission | 2 |
| 3 | При ймовірності відрахування з Університету | expulsion risk | 3 |
| 4 | При вирішенні питань, не пов'язаних із навчанням | non academic | 4 |
| 5 | При переведенні на інший факультет чи форму здобуття освіти | transfer | 5 |

## Q15. `corruption_initiator`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Якщо у Вас був особистий досвід або Вам відомі прояви корупції в Університеті, від кого, на Вашу думку, частіше надходила ініціатива участі в корупційній схемі?
- **English (translation):** If you have had personal experience of, or are aware of, manifestations of corruption at the University, from whom, in your opinion, did the initiative to participate in a corruption scheme more often come?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Самого здобувача чи його рідних | student family | 1 |
| 2 | Викладача | faculty | 2 |
| 3 | Інших працівників Університету | other staff | 3 |

## Q16. `corruption_perpetrator`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Хто, на Вашу думку, є суб'єктом правопорушення в корупційній схемі?
- **English (translation):** Who, in your opinion, is the offending party in a corruption scheme?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Порушником є той, хто пропонує неправомірну вигоду | offerer | 1 |
| 2 | Закон порушує той, хто отримує неправомірну вигоду | receiver | 2 |
| 3 | Правопорушниками є всі учасники корупційної схеми | all parties | 3 |
| 4 | Ніхто з названих вище не порушує закон | no one | 4 |

## Q17. `anticorruption_attitude`

- **Type:** Ordinal
- **Ukrainian (original):** Ваше ставлення до Закону України «Про запобігання корупції»:
- **English (translation):** Your attitude toward the Law of Ukraine “On the Prevention of Corruption”:

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Я категорично проти корупції | strongly against | 1 |
| 2 | Належне виконання вимог цього закону залежить від конкретної ситуації, за останні 3 роки існували відомі мені випадки порушень антикорупційного законодавства в Університеті | situational violations | 2 |
| 3 | Вважаю, що в умовах сьогодення майже неможливо неухильно виконувати вимоги цього закону, протягом останнього року існували відомі мені випадки порушень антикорупційного законодавства в Університеті | impossible comply | 3 |

## Q18. `grading_bias`

- **Type:** Ordinal
- **Ukrainian (original):** На Вашу думку, яка ймовірність виникнення випадку необ'єктивного оцінювання викладачами особисто Ваших знань під час поточного та семестрового контролю?
- **English (translation):** In your opinion, what is the probability of biased assessment by instructors of your personal knowledge during current and end-of-semester assessment?

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Низька | low | 1 |
| 2 | Середня | medium | 2 |
| 3 | Висока | high | 3 |

## Q19. `gender`

- **Type:** Categorical (single response)
- **Ukrainian (original):** Ваша стать:
- **English (translation):** Your sex:

**Response options:**

| # | Ukrainian | English | Code |
|---|---|---|---|
| 1 | Жіноча | female | 0 |
| 2 | Чоловіча | male | 1 |

## Q20. `age`

- **Type:** Continuous
- **Ukrainian (original):** Ваш вік:
- **English (translation):** Your age:

**Response:** free numeric entry (observed range 17–55 years).

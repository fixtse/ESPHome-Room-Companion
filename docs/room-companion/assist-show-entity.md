# Control the panel with Assist

Expose three of the panel's selects to Assist (**Settings → Voice assistants →
Expose**) and a conversation agent can drive the panel without exposing each
entity:

| Select | Options | Choosing one |
| --- | --- | --- |
| **Page** | the carousel pages by name | shows that page |
| **Show entity** | every entity configured on the panel, by name | opens its detail screen |
| **Preset** | the saved presets | switches to that preset |

The options follow the panel's configuration. Each choice wakes the panel from
standby or low-power sleep, and when Assist made it the Assist overlay closes as
soon as the change is done; the spoken reply still plays.

An LLM conversation agent sets these selects directly ("show the desk lamp on
the panel", "switch the panel to the evening preset"). The default agent has no
built-in sentences for select options; add a custom sentence whose
`intent_script` calls `select.select_option` on the select.

## Without saying "on the panel"

Assign the panel to an area so Home Assistant knows where a request came from.

**LLM agent.** Add to the agent's instructions:

> When the user asks to show, open or display something, or to switch to a
> page or preset, and doesn't name a screen, use the Room Companion panel in
> the area the request came from: its **Show entity** select for an entity, its
> **Page** select for a page, its **Preset** select for a preset.

**Built-in agent.** A conversation-triggered automation acts on the panel that
heard the request (`trigger.device_id`). When another device heard it (a Voice
PE, a phone satellite), it uses the panel in that device's area. This one understands English and
Spanish:

- "show calentador", "muestra scroll y zoom": opens an entity (Show entity).
- "show the madrid page", "muestra la página madrid": shows a page.
- "switch to the evening preset", "cambia al modo noche": switches presets.

Spoken names match the select's options ignoring case, punctuation, leading
articles, `&`/"and"/"y" and `+`/"plus", so "show the scroll and zoom" finds
`Scroll & Zoom` and "show timer 2" finds `Timer (2)`. If that area has no panel
or more than one, or there is no device (typed Assist, the companion app), it
uses the panel only if there is exactly one in the house. When
nothing matches it says so instead of "Done".

```yaml
alias: "Room Companion: show / page / preset by voice"
mode: queued
triggers:
  - trigger: conversation
    command:
      - "show {item}"
      - "switch to {item}"
      - "muestra {item}"
      - "cambia (a|al) {item}"
variables:
  es: "{{ trigger.sentence | lower is match('\\s*(muestra|cambia)') }}"
  said: "{{ trigger.slots.item | default('') }}"
  kind: >-
    {% set t = said | lower %}
    {% if t is search('\\b(preset|modo)\\b') %}preset
    {%- elif t is search('\\b(page|p[aá]gina)\\b') %}page
    {%- else %}entity{% endif %}
  panel: >-
    {% set pat = 'select\\..*_show_entity$' %}
    {% set esp = integration_entities('esphome') | select('match', pat) | list %}
    {% set dev = trigger.device_id %}
    {% set own = (device_entities(dev) if dev else []) | select('match', pat) | list %}
    {% set room = area_id(dev) if dev else none %}
    {% set near = (area_entities(room) if room else []) | select('in', esp) | list %}
    {{ (own or (near if near | length == 1 else [])
            or (esp if esp | length == 1 else [])) | first | default('') }}
  target: >-
    {% if panel %}{{ panel[:-12] ~ {'entity': '_show_entity', 'page': '_page',
                                    'preset': '_preset'}[kind] }}{% endif %}
  name: >-
    {{ said | regex_replace('(?i)\\b(preset|modo|page|p[aá]gina)\\b', '')
            | regex_replace('\\s+', ' ') | trim }}
  option: >-
    {% macro norm(s) -%}
      {{ s | lower | replace('&', ' and ') | replace('+', ' plus ')
           | regex_replace('\\by\\b', 'and') | regex_replace('[^\\w ]', ' ')
           | regex_replace('^\\s*(the|an|el|la|los|las|al|del)\\s+', '')
           | regex_replace('\\s+', ' ') | trim }}
    {%- endmacro %}
    {% set ns = namespace(hit='') %}
    {% for o in (state_attr(target, 'options') or []) if target %}
      {% if not ns.hit and norm(o) == norm(name) %}{% set ns.hit = o %}{% endif %}
    {% endfor %}
    {{ ns.hit }}
actions:
  - choose:
      - conditions: "{{ not panel }}"
        sequence:
          - set_conversation_response: >-
              {{ 'No sé qué panel usar.' if es else 'I could not tell which panel to use.' }}
      - conditions: "{{ not option }}"
        sequence:
          - set_conversation_response: >-
              {{ ('No encontré ' ~ name ~ ' en el panel.') if es
                 else ('I could not find ' ~ name ~ ' on the panel.') }}
    default:
      - action: select.select_option
        target: { entity_id: "{{ target }}" }
        data: { option: "{{ option }}" }
      - set_conversation_response: >-
          {% if kind == 'preset' %}{{ ('Preset ' ~ option ~ (' aplicado.' if es else ' applied.')) }}
          {%- else %}{{ ('Mostrando ' if es else 'Showing ') ~ option ~ '.' }}{% endif %}
```

Notes:

- Sentence triggers win over Home Assistant's built-in sentences, so the
  recipe avoids common command verbs: "open the garage door" still reaches the
  built-in commands. Add another verb only if no built-in sentence starts with
  it.
- Pages need the word "page"/"página" and presets "preset"/"modo"; a page and an
  entity with the same name are told apart that way.
- Sentence triggers run before any conversation agent, even an LLM agent with
  "Prefer handling commands locally" off. With an LLM agent such as Zero, a
  request this recipe can't resolve gets its "could not find" reply instead of
  the agent's handling (for example of a misheard name), so leave the recipe
  out, or drop its `show`/`muestra` sentences, if you rely on the agent.
- Speech-to-Phrase does not learn wildcard sentences, so this needs a full
  speech-to-text engine (Home Assistant Cloud, Whisper, Azure and others).
- Tested with typed text sent as if from the 3.5" panel, not by voice on the
  panels.

## Actions for automations

- `esphome.<device>_show_entity` (`entity_id`, `detail`): shows the page of a
  configured entity, or its detail screen with `detail: true`. An entity that is
  not on the panel is ignored (logged as a warning).
- `esphome.<device>_apply_preset` (`name`): switches to a saved preset.

Home Assistant lists them under **Developer tools → Actions** once the panel
connects.

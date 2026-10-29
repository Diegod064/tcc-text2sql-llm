{% macro generate_schema_name(custom_schema_name, node) %}
  {#- TCC: var 'sufixo_schema' (ex.: '_v2') constrói intermediate e marts em schemas separados, sem sobrescrever os originais -#}
  {%- if custom_schema_name is none -%}
    {{ target.schema }}
  {%- elif custom_schema_name in ['intermediate', 'marts'] -%}
    {{ custom_schema_name ~ var('sufixo_schema', '') }}
  {%- else -%}
    {{ custom_schema_name }}
  {%- endif -%}
{% endmacro %}
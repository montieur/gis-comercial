# GIS Comercial · Municípios do Brasil

Mapa web para pesquisar qualquer município brasileiro e obter a **área urbana** (setores censitários IBGE 2022) e as **vias transitáveis por veículo dentro das manchas urbanas** (OpenStreetMap). Para cada município saem um relatório em PDF e os arquivos GIS para download. É a base de quantitativos usada para orçar o mapeamento 360° com veículo.

**[Abrir o mapa →](https://montieur.github.io/gis-comercial/)** · [Manual de uso](MANUAL.md)

![Visão geral do mapa: municípios da base coloridos pelo total de vias transitáveis](docs/portfolio/visao_geral.jpg)

## O que dá para fazer

- **Explorar a base**: ranking dos municípios por vias transitáveis, área urbana, densidade de vias ou percentual urbano, com o mapa colorido pelo indicador escolhido.
- **Pesquisar qualquer município do Brasil**: os que ainda não estão na base são gerados sob demanda, em poucos minutos, pelo mesmo método.
- **Ver o detalhe**: indicadores, distritos e manchas urbanas, vias desenhadas no zoom de rua e procedência de cada fonte.
- **Saber se os dados envelheceram**: o mapa confere se o IBGE publicou um arquivo novo ou se as vias mudaram no OpenStreetMap desde a geração, e oferece a atualização.
- **Baixar**: Shapefile (SIRGAS 2000 / UTM) e KMZ com limite, área urbana, área rural e vias urbanas e rurais, além do relatório PDF de um ou de vários municípios.
- **Usar no celular**: painel deslizante, instalável na tela inicial (PWA) e com tema claro ou escuro, conforme o sistema.

<p>
  <img src="docs/portfolio/detalhe.jpg" alt="Detalhe de Caruaru: indicadores, fontes de dados e vias dentro da mancha urbana" width="68%">
  <img src="docs/portfolio/celular.jpg" alt="Detalhe de Bezerros no celular" width="29%">
</p>

## Como funciona

```mermaid
flowchart LR
  U[Navegador<br>Leaflet + jsPDF] -- pedido --> F[Supabase Edge Function<br>gc-solicitar]
  F -- valida no IBGE,<br>limita abuso --> Q[(Fila no Postgres)]
  Q --> W[GitHub Actions<br>worker Python a cada 5 min]
  W -- setores 2022 --> IBGE[(IBGE)]
  W -- vias --> OSM[(Overpass / OSM)]
  W -- JSON do município --> S[(Supabase Storage)]
  W -- SHP, KMZ, PDF --> D[(Google Drive)]
  S --> U
```

- **Site estático** no GitHub Pages: os municípios de origem vêm embutidos (`data.js`) e o resto é carregado do Supabase.
- **Edge Function** (`supabase/functions/gc-solicitar`): recebe o pedido, valida o código no IBGE, aplica limites por visitante e põe o pedido na fila.
- **Worker** (`worker/`, GitHub Actions): gera o município (setores IBGE → manchas urbanas; Overpass → vias transitáveis recortadas nas manchas; medição em UTM no fuso do município), exporta os arquivos GIS e renderiza o PDF no Chrome headless, com o mesmo código do botão do site. A geração roda no Actions porque o Overpass recusa o ambiente das Edge Functions.
- **Conferência de fontes**: compara `Last-Modified` e tamanho do arquivo do IBGE e consulta no Overpass as vias alteradas desde a extração (filtro `newer`).

## Método e controle de qualidade

- **Área urbana**: setores censitários IBGE 2022 com `CD_SIT` 1, 2 ou 3, agrupados em manchas por distrito.
- **Vias transitáveis (critério 360°)**: `highway` de motorway a track, inclusive `*_link`, `road` e `track`, sem acesso privado ou proibido a veículos e sem `service=driveway/parking_aisle/drive-through`. **Só o trecho dentro das manchas** conta.
- **Auditoria da base de origem (CONIAPE)**: os 39 municípios de PE foram reextraídos do OSM e comparados mancha a mancha com a extração original. Apenas Caruaru tinha corte, com só ~15% das vias do centro (+65% após a revisão); 36 batem com diferença entre −0,5% e +1,3%, e 2 ficam entre 5% e 10%, o que é compatível com mapeamento novo no OSM. Resultado em [`dados/auditoria_vias_osm.csv`](dados/auditoria_vias_osm.csv).

## Tecnologias

Leaflet · jsPDF · JavaScript sem framework nem build · Supabase (Postgres, Storage, Edge Functions em Deno/TypeScript) · Python (GeoPandas, Shapely, pyproj, pyogrio) · GitHub Actions · Google Drive API · PyQGIS para o preparo da base de origem

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| `index.html`, `base.js`, `relatorio.js` | o mapa, a integração com o servidor e o relatório PDF |
| `data.js` | municípios de origem, gerado por `build/build_data.py` |
| `worker/` | geração, exportação, conferência de fontes e PDFs (GitHub Actions) |
| `supabase/` | migrações do banco e a Edge Function |
| `build/` | scripts de preparo da base, auditoria de vias e prints do manual |
| `dados/` | pacote para download (GeoPackage, Shapefile, CSVs, auditoria) |

## Rodar localmente

```bash
python -m http.server 8791
```

Depois, abra http://localhost:8791. Sem `config.js` preenchido, o mapa funciona só com os municípios embutidos (busca e geração ficam desativadas). A parte de servidor está descrita no [manual](MANUAL.md#parte-4-atualizar-e-publicar-manutenção).

## Dados e créditos

Malha municipal e setores censitários: IBGE · Vias: © colaboradores do OpenStreetMap (ODbL) · Imagem de satélite: Esri · Base de origem: CONIAPE · Desenvolvido .

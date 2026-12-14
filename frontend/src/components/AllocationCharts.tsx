import { useEffect, useRef } from 'react';
import { init, use, type ComposeOption } from 'echarts/core';
import {
  BarChart,
  PieChart,
  type BarSeriesOption,
  type PieSeriesOption,
} from 'echarts/charts';
import {
  GridComponent,
  MarkLineComponent,
  TooltipComponent,
  type GridComponentOption,
  type TooltipComponentOption,
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import { percent } from '../optimization/allocation-view';
import type { Allocation } from '../optimization/types';

use([
  BarChart,
  PieChart,
  GridComponent,
  MarkLineComponent,
  TooltipComponent,
  CanvasRenderer,
]);

type ChartOption = ComposeOption<
  | BarSeriesOption
  | PieSeriesOption
  | GridComponentOption
  | TooltipComponentOption
>;

function Chart({ option, height }: { option: ChartOption; height: number }) {
  const container = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!container.current) return;
    const chart = init(container.current);
    chart.setOption(option);
    const resize = new ResizeObserver(() => chart.resize());
    resize.observe(container.current);
    return () => {
      resize.disconnect();
      chart.dispose();
    };
  }, [option]);
  return <div ref={container} style={{ height }} aria-hidden="true" />;
}

export default function AllocationCharts({
  rows,
  maximum,
}: {
  rows: Allocation[];
  maximum: number;
}) {
  const positive = rows.filter((asset) => asset.weight > 0);
  const tooltip: TooltipComponentOption = {
    renderMode: 'richText',
    trigger: 'item',
    confine: true,
    valueFormatter: (value) => percent.format(Number(value)),
  };
  const colors = [
    '#0d5a52',
    '#367d72',
    '#9a5e2b',
    '#45768f',
    '#79567b',
    '#807633',
  ];
  return (
    <div className="chart-grid">
      <figure className="panel chart">
        <figcaption>Distribución del capital</figcaption>
        <Chart
          height={265}
          option={{
            animation: false,
            color: colors,
            tooltip,
            series: [
              {
                type: 'pie',
                radius: ['51%', '76%'],
                label: { show: false },
                labelLine: { show: false },
                data: positive.map((asset) => ({
                  name: asset.assetId,
                  value: asset.weight,
                })),
              },
            ],
          }}
        />
        <details>
          <summary>Ver porcentajes por segmento</summary>
          <ul className="legend-list">
            {positive.map((asset) => (
              <li key={asset.assetId}>
                {asset.assetId} · {percent.format(asset.weight)}
              </li>
            ))}
          </ul>
        </details>
      </figure>
      <figure className="panel chart">
        <figcaption>Peso por activo</figcaption>
        <p>
          Referencia del gráfico: {percent.format(maximum)} de peso máximo.
          Consulta la tabla para el detalle.
        </p>
        <div className="bar-scroll">
          <Chart
            height={Math.max(230, rows.length * 30 + 38)}
            option={{
              animation: false,
              tooltip,
              grid: {
                left: 10,
                right: 20,
                top: 10,
                bottom: 18,
                outerBoundsMode: 'same',
              },
              xAxis: {
                type: 'value',
                axisLabel: {
                  formatter: (value: number) => percent.format(value),
                },
              },
              yAxis: {
                type: 'category',
                inverse: true,
                data: rows.map((asset) => asset.assetId),
                axisLabel: { width: 100, overflow: 'truncate' },
              },
              series: [
                {
                  type: 'bar',
                  itemStyle: { color: colors[0] },
                  barMaxWidth: 18,
                  data: rows.map((asset) => asset.weight),
                  markLine: {
                    symbol: 'none',
                    label: { show: false },
                    lineStyle: { color: '#85521e', type: 'dashed' },
                    data: [{ xAxis: maximum }],
                  },
                },
              ],
            }}
          />
        </div>
      </figure>
    </div>
  );
}

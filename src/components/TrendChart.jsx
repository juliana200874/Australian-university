import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts'

export default function TrendChart({ data, dataKey, label, formatter, color = '#0071e3', insight }) {
  return (
    <div className="bg-apple-gray rounded-2xl p-5">
      <p className="label mb-1">{label}</p>
      {insight && (
        <p className="text-xs text-apple-muted mb-4 italic">{insight}</p>
      )}
      <ResponsiveContainer width="100%" height={180}>
        <LineChart data={data} margin={{ top: 4, right: 8, left: 0, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e5e5e5" />
          <XAxis dataKey="year" tick={{ fontSize: 11, fill: '#6e6e73' }} />
          <YAxis
            tick={{ fontSize: 11, fill: '#6e6e73' }}
            tickFormatter={formatter}
            width={52}
          />
          <Tooltip
            formatter={(v) => [formatter ? formatter(v) : v, label]}
            contentStyle={{ borderRadius: 12, border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,0.12)', fontSize: 13 }}
          />
          <Line
            type="monotone"
            dataKey={dataKey}
            stroke={color}
            strokeWidth={2.5}
            dot={{ fill: color, r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

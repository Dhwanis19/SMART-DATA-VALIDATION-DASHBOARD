# visualization.py
# Orange wave-style dark charts — fixed for matplotlib compatibility

import io
import base64
import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import warnings
warnings.filterwarnings('ignore')


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight',
                dpi=150, facecolor=fig.get_facecolor())
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    buf.close()
    return encoded


def dark_style(ax, fig):
    """Apply dark orange theme — using proper matplotlib RGBA tuples (not strings)."""
    BG = '#0d0b08'
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    # ✅ FIX: matplotlib does NOT support 'rgba(...)' CSS strings
    # Use (R, G, B, A) tuples with values 0.0–1.0 instead
    ax.tick_params(colors=(0.94, 0.92, 0.89, 0.35), labelsize=8)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color((1.0, 1.0, 1.0, 0.06))
    ax.spines['bottom'].set_color((1.0, 1.0, 1.0, 0.06))

    ax.yaxis.label.set_color((0.94, 0.92, 0.89, 0.4))
    ax.xaxis.label.set_color((0.94, 0.92, 0.89, 0.4))
    ax.title.set_color('#f0ebe3')


class ChartGenerator:

    ORANGE      = '#f97316'
    AMBER       = '#f59e0b'
    ORANGE_DARK = '#ea580c'
    BG          = '#0d0b08'

    # Grid color as RGBA tuple (not CSS string)
    GRID_COLOR  = (1.0, 1.0, 1.0, 0.04)

    # ── Bar chart with glow ───────────────────────────────────
    def bar_chart(self, stats: dict, title: str = "Column Overview"):
        if not stats:
            return {"error": "No stats provided"}

        columns = list(stats.keys())
        means   = [stats[col].get("mean", 0) for col in columns]

        fig, ax = plt.subplots(figsize=(9, 4.5), facecolor=self.BG)
        dark_style(ax, fig)

        x = np.arange(len(columns))

        for i, (col, val) in enumerate(zip(columns, means)):
            alpha = 0.6 + 0.4 * (i / max(len(columns) - 1, 1))
            ax.bar(i, val, color=self.ORANGE, alpha=alpha,
                   width=0.55, zorder=3)
            # glow under each bar
            ax.bar(i, val, color=self.ORANGE, alpha=0.12,
                   width=0.75, zorder=2)
            ax.text(i, val + max(means) * 0.02, f'{val:.1f}',
                    ha='center', va='bottom',
                    fontsize=8, color=self.AMBER, fontweight='bold')

        ax.set_xticks(x)
        ax.set_xticklabels(columns, rotation=25, ha='right', fontsize=8)
        ax.set_title(title, fontsize=11, fontweight='bold',
                     pad=14, color='#f0ebe3')
        # ✅ FIX: use tuple not 'rgba(...)' string
        ax.grid(axis='y', color=self.GRID_COLOR, linewidth=0.5, zorder=1)
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "bar"}

    # ── Orange wave line chart ────────────────────────────────
    def line_chart(self, values: list, column_name: str = "Values"):
        if not values:
            return {"error": "No values provided"}

        if len(values) > 300:
            step   = len(values) // 300
            values = values[::step]

        x = np.linspace(0, len(values) - 1, len(values))
        y = np.array(values, dtype=float)

        fig, ax = plt.subplots(figsize=(9, 4.5), facecolor=self.BG)
        dark_style(ax, fig)

        ax.fill_between(x, y, alpha=0.35, color=self.ORANGE)
        ax.fill_between(x, y, alpha=0.15, color=self.AMBER)

        ax.plot(x, y, color=self.AMBER, linewidth=1.8, zorder=5,
                path_effects=[
                    pe.Stroke(linewidth=4, foreground=self.ORANGE, alpha=0.3),
                    pe.Normal()
                ])

        peak_idx = np.argmax(y)
        ax.axvline(x[peak_idx], color=self.ORANGE, linewidth=0.8,
                   alpha=0.5, linestyle='--')
        ax.text(x[peak_idx], ax.get_ylim()[1] * 0.95,
                f'{y[peak_idx]:.1f}',
                color=self.AMBER, fontsize=8, ha='center')

        ax.set_title(f'Trend — {column_name}', fontsize=11,
                     fontweight='bold', pad=14, color='#f0ebe3')
        # ✅ FIX: tuple not string
        ax.grid(color=self.GRID_COLOR, linewidth=0.4)
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "line"}

    # ── Donut pie chart ───────────────────────────────────────
    def pie_chart(self, value_counts: dict, column_name: str = "Category"):
        if not value_counts:
            return {"error": "No data"}

        sorted_items = sorted(value_counts.items(),
                              key=lambda x: x[1], reverse=True)
        if len(sorted_items) > 6:
            top    = dict(sorted_items[:6])
            others = sum(v for _, v in sorted_items[6:])
            top["Other"] = others
        else:
            top = dict(sorted_items)

        labels  = list(top.keys())
        sizes   = list(top.values())

        palette = [
            '#f97316', '#f59e0b', '#ea580c',
            '#fb923c', '#d97706', '#c2410c', '#92400e'
        ]

        fig, ax = plt.subplots(figsize=(8, 5.5), facecolor=self.BG)
        dark_style(ax, fig)

        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=None,
            colors=palette[:len(labels)],
            autopct='%1.1f%%',
            startangle=140,
            pctdistance=0.75,
            wedgeprops=dict(edgecolor=self.BG, linewidth=2, width=0.6)
        )

        for at in autotexts:
            at.set_fontsize(8)
            at.set_color('white')
            at.set_fontweight('bold')

        ax.legend(wedges, labels,
                  loc='center left',
                  bbox_to_anchor=(0.85, 0, 0.5, 1),
                  fontsize=8, frameon=False,
                  labelcolor='#f0ebe3')

        ax.set_title(f'Distribution — {column_name}',
                     fontsize=11, fontweight='bold',
                     pad=14, color='#f0ebe3')
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "pie"}

    # ── Orange wave histogram ─────────────────────────────────
    def histogram(self, values: list, column_name: str = "Values"):
        if not values:
            return {"error": "No values"}

        fig, ax = plt.subplots(figsize=(9, 4.5), facecolor=self.BG)
        dark_style(ax, fig)

        counts, bin_edges = np.histogram(values, bins=25)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        ax.fill_between(bin_centers, counts, alpha=0.45,
                        color=self.ORANGE, interpolate=True)
        ax.fill_between(bin_centers, counts, alpha=0.2,
                        color=self.AMBER, interpolate=True)

        ax.plot(bin_centers, counts, color=self.AMBER, linewidth=2,
                path_effects=[
                    pe.Stroke(linewidth=5, foreground=self.ORANGE, alpha=0.25),
                    pe.Normal()
                ])

        mean_val   = float(np.mean(values))
        median_val = float(np.median(values))

        ax.axvline(mean_val, color=self.AMBER, linewidth=1.2,
                   linestyle='--', alpha=0.8,
                   label=f'Mean: {mean_val:.2f}')
        ax.axvline(median_val, color='#22c55e', linewidth=1.2,
                   linestyle='--', alpha=0.8,
                   label=f'Median: {median_val:.2f}')

        ax.legend(fontsize=8, frameon=False, labelcolor='#f0ebe3')
        ax.set_title(f'Distribution — {column_name}',
                     fontsize=11, fontweight='bold',
                     pad=14, color='#f0ebe3')
        # ✅ FIX: tuple not string
        ax.grid(color=self.GRID_COLOR, linewidth=0.4)
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "histogram"}

    # ── Scatter with glow ─────────────────────────────────────
    def scatter_chart(self, x_values: list, y_values: list,
                      x_name: str = "X", y_name: str = "Y"):
        if not x_values or not y_values:
            return {"error": "Need X and Y values"}

        min_len  = min(len(x_values), len(y_values))
        x_values = x_values[:min_len]
        y_values = y_values[:min_len]

        fig, ax = plt.subplots(figsize=(9, 4.5), facecolor=self.BG)
        dark_style(ax, fig)

        ax.scatter(x_values, y_values, color=self.ORANGE,
                   alpha=0.12, s=80, zorder=2)
        ax.scatter(x_values, y_values, color=self.AMBER,
                   alpha=0.75, s=22, zorder=3,
                   edgecolors=self.ORANGE, linewidth=0.4)

        try:
            z  = np.polyfit(x_values, y_values, 1)
            p  = np.poly1d(z)
            xs = sorted(x_values)
            ax.plot(xs, p(xs), color=self.ORANGE, linewidth=1.4,
                    linestyle='--', alpha=0.7, label='Trend')
            ax.legend(fontsize=8, frameon=False, labelcolor='#f0ebe3')
        except Exception:
            pass

        ax.set_title(f'{x_name} vs {y_name}', fontsize=11,
                     fontweight='bold', pad=14, color='#f0ebe3')
        # ✅ FIX: tuple not string
        ax.grid(color=self.GRID_COLOR, linewidth=0.4)
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "scatter"}

    # ── Orange boxplot ────────────────────────────────────────
    def boxplot(self, data_dict: dict):
        if not data_dict:
            return {"error": "No data"}

        labels = list(data_dict.keys())
        values = list(data_dict.values())

        fig, ax = plt.subplots(figsize=(9, 4.5), facecolor=self.BG)
        dark_style(ax, fig)

        bp = ax.boxplot(
            values, labels=labels, patch_artist=True, notch=False,
            medianprops=dict(color=self.AMBER, linewidth=2.5),
            whiskerprops=dict(color=self.ORANGE, alpha=0.6),
            capprops=dict(color=self.ORANGE, alpha=0.6),
            flierprops=dict(marker='o', markerfacecolor=self.AMBER,
                            markersize=3, alpha=0.5)
        )

        for patch in bp['boxes']:
            patch.set_facecolor(self.ORANGE)
            patch.set_alpha(0.25)
            patch.set_edgecolor(self.ORANGE)

        ax.set_title('Spread & Outliers', fontsize=11,
                     fontweight='bold', pad=14, color='#f0ebe3')
        plt.xticks(rotation=25, ha='right')
        # ✅ FIX: tuple not string
        ax.grid(axis='y', color=self.GRID_COLOR, linewidth=0.4)
        plt.tight_layout()

        return {"success": True, "chart": fig_to_base64(fig), "type": "boxplot"}

    # ── Generate all ──────────────────────────────────────────
    def generate_all(self, df_stats: dict, df):
        charts  = {}
        numeric = df.select_dtypes(include=np.number).columns.tolist()

        if not numeric:
            return {"error": "No numeric columns found"}

        charts['bar'] = self.bar_chart(df_stats.get("column_stats", {}))

        first_col      = numeric[0]
        charts['line'] = self.line_chart(df[first_col].dropna().tolist(), first_col)

        charts['histogram'] = self.histogram(df[first_col].dropna().tolist(), first_col)

        box_data = {col: df[col].dropna().tolist() for col in numeric}
        charts['boxplot'] = self.boxplot(box_data)

        if len(numeric) >= 2:
            charts['scatter'] = self.scatter_chart(
                df[numeric[0]].dropna().tolist(),
                df[numeric[1]].dropna().tolist(),
                numeric[0], numeric[1]
            )

        text_cols = df.select_dtypes(include='object').columns.tolist()
        if text_cols:
            counts        = df[text_cols[0]].value_counts().to_dict()
            charts['pie'] = self.pie_chart(counts, text_cols[0])

        return {
            "success"   : True,
            "charts"    : charts,
            "generated" : len(charts),
            "timestamp" : datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
# visualization.py
# Generates all charts with orange highlighting and dark theme
# Same structure as before — just upgraded with glow and warm styling

import io
import base64
import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from utils.decorators import log_decorator, timer_decorator, error_handler


def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight',
                dpi=150, facecolor=fig.get_facecolor())
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    buf.close()
    return encoded


def apply_style(ax, fig, title: str,
                xlabel: str = "", ylabel: str = ""):
    # dark background matching dashboard theme
    fig.patch.set_facecolor('#0d0b08')
    ax.set_facecolor('#111009')

    ax.set_title(title, fontsize=12, fontweight='bold',
                 pad=14, color='#f0ebe3')
    ax.set_xlabel(xlabel, fontsize=9, color='rgba(240,235,227,0.4)')
    ax.set_ylabel(ylabel, fontsize=9, color='rgba(240,235,227,0.4)')

    ax.tick_params(colors='#888070', labelsize=8)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#2a2520')
    ax.spines['bottom'].set_color('#2a2520')

    ax.grid(color='#1e1a14', linewidth=0.6, linestyle='--')


class ChartGenerator:

    ORANGE = '#f97316'
    AMBER  = '#f59e0b'
    DARK   = '#ea580c'
    BG     = '#0d0b08'

    # ── Bar Chart ─────────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def bar_chart(self, stats: dict, title: str = "Column Means"):
        if not stats:
            return {"error": "No stats provided"}

        columns = list(stats.keys())
        means   = [stats[col].get("mean", 0) for col in columns]

        fig, ax = plt.subplots(figsize=(9, 5), facecolor=self.BG)
        apply_style(ax, fig, title, "Columns", "Mean Value")

        x = np.arange(len(columns))

        # glow layer behind bars
        ax.bar(x, means,
               color=self.ORANGE, alpha=0.12,
               width=0.75, zorder=1)

        # main bars with orange gradient feel
        bars = ax.bar(x, means,
                      color=self.ORANGE, alpha=0.85,
                      width=0.5, zorder=2,
                      edgecolor=self.AMBER,
                      linewidth=0.8)

        # highlight the tallest bar
        max_idx = means.index(max(means))
        bars[max_idx].set_facecolor(self.AMBER)
        bars[max_idx].set_edgecolor('#ffffff')
        bars[max_idx].set_linewidth(1.2)

        # value labels on top
        for bar, val in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + max(means) * 0.015,
                    f'{val:.2f}',
                    ha='center', va='bottom',
                    fontsize=8, color=self.AMBER,
                    fontweight='bold')

        ax.set_xticks(x)
        ax.set_xticklabels(columns, rotation=25, ha='right')
        plt.tight_layout()

        return {"success": True,
                "chart": fig_to_base64(fig), "type": "bar"}

    # ── Line Chart ────────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def line_chart(self, values: list, column_name: str = "Values"):
        if not values:
            return {"error": "No values provided"}

        if len(values) > 300:
            step   = len(values) // 300
            values = values[::step]

        x = np.arange(len(values))
        y = np.array(values, dtype=float)

        fig, ax = plt.subplots(figsize=(9, 5), facecolor=self.BG)
        apply_style(ax, fig,
                    f"Trend — {column_name}", "Row Index", column_name)

        # filled wave area — key part of the inspo look
        ax.fill_between(x, y, alpha=0.35, color=self.ORANGE)
        ax.fill_between(x, y, alpha=0.12, color=self.AMBER)

        # glowing line on top
        ax.plot(x, y,
                color=self.AMBER, linewidth=2,
                zorder=5,
                path_effects=[
                    pe.Stroke(linewidth=5,
                              foreground=self.ORANGE,
                              alpha=0.3),
                    pe.Normal()
                ])

        # dot at peak value
        peak = int(np.argmax(y))
        ax.scatter([x[peak]], [y[peak]],
                   color=self.AMBER, s=60,
                   zorder=6, edgecolors='white',
                   linewidth=1)
        ax.annotate(f'  {y[peak]:.1f}',
                    xy=(x[peak], y[peak]),
                    color=self.AMBER, fontsize=8)

        plt.tight_layout()
        return {"success": True,
                "chart": fig_to_base64(fig), "type": "line"}

    # ── Pie Chart ─────────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def pie_chart(self, value_counts: dict,
                  column_name: str = "Category"):
        if not value_counts:
            return {"error": "No data provided"}

        sorted_items = sorted(value_counts.items(),
                              key=lambda x: x[1], reverse=True)
        if len(sorted_items) > 6:
            top    = dict(sorted_items[:6])
            others = sum(v for _, v in sorted_items[6:])
            top["Other"] = others
        else:
            top = dict(sorted_items)

        labels = list(top.keys())
        sizes  = list(top.values())

        # warm orange palette
        palette = ['#f97316','#f59e0b','#ea580c',
                   '#fb923c','#d97706','#c2410c','#92400e']

        fig, ax = plt.subplots(figsize=(8, 5.5), facecolor=self.BG)
        fig.patch.set_facecolor(self.BG)
        ax.set_facecolor(self.BG)

        wedges, texts, autotexts = ax.pie(
            sizes, labels=None,
            colors=palette[:len(labels)],
            autopct='%1.1f%%',
            startangle=140,
            pctdistance=0.78,
            wedgeprops=dict(edgecolor='#0d0b08',
                            linewidth=2,
                            width=0.6)   # donut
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

        ax.set_title(f"Distribution — {column_name}",
                     fontsize=12, fontweight='bold',
                     pad=14, color='#f0ebe3')
        plt.tight_layout()

        return {"success": True,
                "chart": fig_to_base64(fig), "type": "pie"}

    # ── Histogram ─────────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def histogram(self, values: list, column_name: str = "Values"):
        if not values:
            return {"error": "No values provided"}

        fig, ax = plt.subplots(figsize=(9, 5), facecolor=self.BG)
        apply_style(ax, fig,
                    f"Distribution — {column_name}",
                    column_name, "Frequency")

        # compute histogram manually for wave effect
        counts, bin_edges = np.histogram(values, bins=22)
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        # filled wave
        ax.fill_between(bin_centers, counts,
                        alpha=0.45, color=self.ORANGE,
                        interpolate=True)
        ax.fill_between(bin_centers, counts,
                        alpha=0.18, color=self.AMBER,
                        interpolate=True)

        # glowing outline
        ax.plot(bin_centers, counts,
                color=self.AMBER, linewidth=2,
                path_effects=[
                    pe.Stroke(linewidth=5,
                              foreground=self.ORANGE,
                              alpha=0.25),
                    pe.Normal()
                ])

        # highlight tallest bar
        peak_idx = int(np.argmax(counts))
        ax.bar(bin_centers[peak_idx], counts[peak_idx],
               width=(bin_edges[1]-bin_edges[0]),
               color=self.AMBER, alpha=0.5,
               zorder=3)

        # mean and median lines
        mean_val   = float(np.mean(values))
        median_val = float(np.median(values))

        ax.axvline(mean_val, color=self.AMBER,
                   linewidth=1.4, linestyle='--',
                   label=f'Mean: {mean_val:.2f}')
        ax.axvline(median_val, color='#22c55e',
                   linewidth=1.4, linestyle='--',
                   label=f'Median: {median_val:.2f}')

        ax.legend(fontsize=8, frameon=False,
                  labelcolor='#f0ebe3')
        plt.tight_layout()

        return {"success": True,
                "chart": fig_to_base64(fig), "type": "histogram"}

    # ── Scatter Chart ─────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def scatter_chart(self, x_values: list, y_values: list,
                      x_name: str = "X", y_name: str = "Y"):
        if not x_values or not y_values:
            return {"error": "Need both X and Y values"}

        min_len  = min(len(x_values), len(y_values))
        x_values = x_values[:min_len]
        y_values = y_values[:min_len]

        fig, ax = plt.subplots(figsize=(9, 5), facecolor=self.BG)
        apply_style(ax, fig,
                    f"{x_name} vs {y_name}", x_name, y_name)

        # glow layer
        ax.scatter(x_values, y_values,
                   color=self.ORANGE, alpha=0.1,
                   s=80, zorder=2)

        # main dots
        ax.scatter(x_values, y_values,
                   color=self.AMBER, alpha=0.75,
                   s=24, zorder=3,
                   edgecolors=self.ORANGE,
                   linewidth=0.5)

        # trend line
        try:
            z  = np.polyfit(x_values, y_values, 1)
            p  = np.poly1d(z)
            xs = sorted(x_values)
            ax.plot(xs, p(xs),
                    color=self.ORANGE,
                    linewidth=1.5,
                    linestyle='--',
                    alpha=0.8,
                    label='Trend line')
            ax.legend(fontsize=8, frameon=False,
                      labelcolor='#f0ebe3')
        except Exception:
            pass

        plt.tight_layout()
        return {"success": True,
                "chart": fig_to_base64(fig), "type": "scatter"}

    # ── Boxplot ───────────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def boxplot(self, data_dict: dict):
        if not data_dict:
            return {"error": "No data provided"}

        labels = list(data_dict.keys())
        values = list(data_dict.values())

        fig, ax = plt.subplots(figsize=(9, 5), facecolor=self.BG)
        apply_style(ax, fig,
                    "Spread & Outliers — All Columns",
                    "Columns", "Value Range")

        bp = ax.boxplot(values, labels=labels,
                        patch_artist=True,
                        notch=False, vert=True,
                        medianprops=dict(color=self.AMBER,
                                         linewidth=2.5),
                        whiskerprops=dict(color=self.ORANGE,
                                          linewidth=1.2,
                                          alpha=0.7),
                        capprops=dict(color=self.ORANGE,
                                      linewidth=1.2),
                        flierprops=dict(marker='o',
                                        markerfacecolor=self.AMBER,
                                        markersize=3,
                                        alpha=0.5,
                                        markeredgewidth=0))

        # orange highlighted boxes
        for patch in bp['boxes']:
            patch.set_facecolor(self.ORANGE)
            patch.set_alpha(0.22)
            patch.set_edgecolor(self.ORANGE)
            patch.set_linewidth(1.2)

        plt.xticks(rotation=25, ha='right')
        plt.tight_layout()

        return {"success": True,
                "chart": fig_to_base64(fig), "type": "boxplot"}

    # ── Generate All ──────────────────────────────────────────
    @log_decorator
    @timer_decorator
    @error_handler
    def generate_all(self, df_stats: dict, df):
        charts  = {}
        numeric = df.select_dtypes(
            include=np.number).columns.tolist()

        if not numeric:
            return {"error": "No numeric columns found"}

        charts['bar'] = self.bar_chart(
            df_stats.get("column_stats", {}))

        first_col = numeric[0]
        charts['line'] = self.line_chart(
            df[first_col].dropna().tolist(), first_col)

        charts['histogram'] = self.histogram(
            df[first_col].dropna().tolist(), first_col)

        box_data = {
            col: df[col].dropna().tolist()
            for col in numeric
        }
        charts['boxplot'] = self.boxplot(box_data)

        if len(numeric) >= 2:
            charts['scatter'] = self.scatter_chart(
                df[numeric[0]].dropna().tolist(),
                df[numeric[1]].dropna().tolist(),
                numeric[0], numeric[1]
            )

        text_cols = df.select_dtypes(
            include='object').columns.tolist()
        if text_cols:
            counts = df[text_cols[0]].value_counts().to_dict()
            charts['pie'] = self.pie_chart(
                counts, text_cols[0])

        return {
            "success"  : True,
            "charts"   : charts,
            "generated": len(charts),
            "timestamp": datetime.datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S")
        }

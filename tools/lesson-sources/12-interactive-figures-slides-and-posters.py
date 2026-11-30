# %% [markdown]
# # Lesson 12: Interactive figures, slides, posters and file formats
# ## What you will learn
# - Interactive charts with Plotly (zoom, hover) for websites, Streamlit apps and talks
# - Interactive web maps with Folium (Leaflet), saved as one HTML file
# - Making the same figure for a paper, a slide and a poster (only the size and font change)
# - File formats: PNG, TIFF, PDF, SVG and EPS, and editing a figure in Inkscape
# - A graphical abstract

# %%
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
import geopandas as gpd
fv = pd.read_csv(DATA + "camels-us/basin-02064000.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
att = pd.read_csv(DATA + "camels-us/camels-us-attributes-671-basins.csv", dtype={"gauge_id": str})

# %% [markdown]
# ## 1. An interactive hydrograph with Plotly
# Drag to zoom, double-click to reset, hover to read values. The range slider at the bottom helps with long records.

# %%
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Bar(x=fv.index, y=fv["Rain"], name="Rainfall (mm/day)", marker_color="#56B4E9", opacity=0.8), secondary_y=True)
fig.add_trace(go.Scatter(x=fv.index, y=fv["Flow"], name="Streamflow (mm/day)", line=dict(color="#0072B2", width=1.3)), secondary_y=False)
fig.update_yaxes(title_text="Streamflow (mm/day)", secondary_y=False, rangemode="tozero")
fig.update_yaxes(title_text="Rainfall (mm/day)", secondary_y=True, autorange="reversed")
fig.update_layout(template="simple_white", font_family="Times New Roman", height=420, legend=dict(orientation="h", y=-0.25),
                  xaxis=dict(rangeslider=dict(visible=True)), margin=dict(l=60, r=60, t=20, b=20))
fig.write_html("interactive-hydrograph.html", include_plotlyjs="cdn")
fig.show()

# %% [markdown]
# ## 2. An interactive scatter: hover to see which catchment
# Very useful when you explore results: hover over an odd point and see its name at once.

# %%
fig = go.Figure(go.Scatter(x=att["aridity"], y=att["runoff_ratio"], mode="markers",
                           marker=dict(size=6, color=att["frac_snow"], colorscale="Cividis", showscale=True,
                                       colorbar=dict(title="Snow<br>fraction")),
                           text=att["gauge_id"] + " " + att["gauge_name"].str.title(),
                           hovertemplate="%{text}<br>Aridity %{x:.2f}<br>Runoff ratio %{y:.2f}<extra></extra>"))
fig.update_layout(template="simple_white", height=420, xaxis_title="Aridity index, PET/P (-)", yaxis_title="Runoff ratio (-)",
                  font_family="Times New Roman")
fig.show()

# %% [markdown]
# ## 3. An interactive web map with Folium
# Each catchment is a circle coloured by its baseflow index; click a circle to see its details. The map is saved as one HTML file
# that you can email, put on GitHub Pages, or show in a talk.

# %%
import branca.colormap as bcm
cmap = bcm.LinearColormap(["#440154", "#21918c", "#fde725"], vmin=0, vmax=1, caption="Baseflow index (-)")
m = folium.Map(location=[39, -96], zoom_start=4, tiles="CartoDB positron")
for _, r in att.iterrows():
    folium.CircleMarker([r["gauge_lat"], r["gauge_lon"]], radius=4, color="black", weight=0.4, fill=True, fill_opacity=0.9,
                        fill_color=cmap(r["baseflow_index"]),
                        popup=folium.Popup(f"<b>{r['gauge_id']}</b><br>{r['gauge_name'].title()}<br>Area {r['area_gages2']:.0f} km²"
                                           f"<br>Baseflow index {r['baseflow_index']:.2f}", max_width=250)).add_to(m)
cmap.add_to(m)
m.save("camels-baseflow-map.html")
m

# %% [markdown]
# The background tiles (CartoDB) need internet. For your own study area, add the catchment boundary with
# `folium.GeoJson("catchment.geojson").add_to(m)` (the file from Lesson 8).
#
# ## 4. One figure, three uses: paper, slide, poster
# Write the figure as a **function** that takes the size and font size. Then you never redraw it by hand.

# %%
def fdc_figure(width_mm, height_mm, base_font):
    fk.pub_style(base=base_font)
    fig, ax = plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4), layout="constrained")
    q = np.sort(fv["Flow"].values)[::-1]; p = np.arange(1, len(q) + 1) / (len(q) + 1) * 100
    ax.semilogy(p, q, lw=1.2 + base_font / 10)
    fk.log_labels(ax, "y")
    ax.set_xlabel("Exceedance probability (%)"); ax.set_ylabel("Flow (mm/day)")
    return fig

for use, w, h, f in [("paper", 90, 70, 10), ("slide", 250, 140, 20), ("poster", 400, 260, 32)]:
    fig = fdc_figure(w, h, f)
    fig.savefig(f"FDC for {use}.png", dpi=300 if use != "paper" else 600)
    plt.close(fig)
    print(f"{use:7s}: {w} × {h} mm, base font {f} pt")
fk.pub_style()                                           # back to the paper style

# %% [markdown]
# Rule of thumb: on a slide nothing should be smaller than about 18 pt; on an A0 poster, nothing smaller than about 24 pt.
#
# ## 5. File formats
# | Format | Type | Use for |
# |---|---|---|
# | **PNG** | raster (pixels) | Word documents, web, slides. Use 600 dpi for papers |
# | **TIFF** | raster | journals that ask for TIFF (use LZW compression to keep files small) |
# | **PDF** | vector | LaTeX (Overleaf), and journals that accept vector files. Sharp at any zoom |
# | **SVG** | vector | editing in Inkscape (free) or Illustrator: move a label, change a colour |
# | **EPS** | vector (old) | some journals still ask for it; no transparency |

# %%
fig = fdc_figure(90, 70, 10)
fk.save(fig, "Figure FDC", formats=("png", "pdf", "svg", "tif", "eps"))
plt.close(fig)
for f in ["png", "pdf", "svg", "tif", "eps"]:
    print(f"Figure FDC.{f}: {os.path.getsize(f'Figure FDC.{f}') / 1024:.0f} kB")

# %% [markdown]
# **Editing in Inkscape:** open the SVG, ungroup (Ctrl + Shift + G), and move or restyle any item. Because `pub_style` sets
# `svg.fonttype` to keep text as text, labels stay editable. Do small fixes there, but keep the code as the master copy.

# %% [markdown]
# ## 6. A graphical abstract
# Many journals ask for one picture that tells the whole study (often 1328 × 531 pixels, or 13 × 5 cm at 300 dpi). Keep it simple:
# one map, one key result, one arrow or a few words. Little text, large fonts.

# %%
fk.pub_style(base=12)
fig, axes = plt.subplots(1, 3, figsize=(13 / 2.54, 5 / 2.54), layout="constrained", gridspec_kw=dict(width_ratios=[1, 1, 1]))
axes[0].scatter(att["gauge_lon"], att["gauge_lat"], c=att["baseflow_index"], s=2, cmap="viridis"); axes[0].set_axis_off()
axes[0].set_title("671 catchments", fontsize=11)
axes[1].text(0.5, 0.5, "Catchment\nattributes\n→ machine\nlearning", ha="center", va="center", fontsize=11, fontweight="bold")
axes[1].set_axis_off()
axes[2].scatter(att["aridity"], att["baseflow_index"], s=2, color="0.3"); axes[2].set_xscale("log"); fk.log_labels(axes[2], "x")
axes[2].set_xlabel("Aridity"); axes[2].set_ylabel("Baseflow index"); axes[2].tick_params(labelsize=8)
fig.savefig("Graphical abstract.png", dpi=300)
fk.pub_style()
plt.show()

# %% [markdown]
# ## Exercises
# 1. Make an interactive Plotly version of the flow duration curves of the four catchments (Lesson 2).
# 2. Add your catchment from Lesson 8 to a Folium map with satellite tiles
#    (`folium.TileLayer("Esri.WorldImagery").add_to(m)`).
# 3. Make the study area map of Lesson 9 in a slide version (250 × 140 mm, base font 18).

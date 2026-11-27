# Testing my GitHub connection
st.markdown("#### Duplicate records")
        st.dataframe(df[df.duplicated(keep=False)].head(100),use_container_width=True)
    st.markdown("#### Missing-value detail")
    st.dataframe(missdf,use_container_width=True,hide_index=True)
    if numeric:
        st.markdown("#### Numeric summary")
        st.dataframe(df[numeric].describe().T,use_container_width=True)
    else:
        st.info("No numeric columns detected.")

with tabs[2]:
    st.markdown("#### Numeric distributions")
    if numeric:
        chosen = st.selectbox("Select numeric column",numeric,key="distribution")
        chart = st.radio("Visualization",["Histogram","Box plot","Violin plot"],horizontal=True)
        if chart == "Histogram":
            fig = px.histogram(df,x=chosen,marginal="box",nbins=40,title=f"Distribution of {chosen}")
        elif chart == "Box plot":
            fig = px.box(df,y=chosen,points="outliers",title=f"Box plot: {chosen}")
        else:
            fig = px.violin(df,y=chosen,box=True,points="outliers",title=f"Violin plot: {chosen}")
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)
    else:
        st.info("No numeric columns to plot.")
    if categorical:
        st.markdown("#### Categorical frequencies")
        cat = st.selectbox("Select categorical column",categorical,key="catfreq")
        top = st.slider("Categories to display",5,30,15)
        counts = df[cat].astype("string").fillna("(Missing)").value_counts().head(top).reset_index()
        counts.columns=[cat,"Count"]
        fig = px.bar(counts,x="Count",y=cat,orientation="h",text="Count",title=f"Top {top} categories in {cat}")
        fig.update_layout(template="plotly_dark",yaxis={"categoryorder":"total ascending"})
        st.plotly_chart(fig,use_container_width=True)

with tabs[3]:
    st.markdown("#### Numeric relationships")
    if len(numeric)>=2:
        xcol = st.selectbox("X axis",numeric,key="scatter_x")
        ylist = [c for c in numeric if c!=xcol]
        ycol = st.selectbox("Y axis",ylist,key="scatter_y")
        coloropts=["None"]+categorical
        color = st.selectbox("Color by category (optional)",coloropts,key="scatter_color")
        fig = px.scatter(df,x=xcol,y=ycol,color=None if color=="None" else color,trendline="ols",opacity=.75,title=f"{xcol} vs {ycol}")
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)
        st.markdown("#### Correlation heatmap")
        corr = df[numeric].corr()
        fig = px.imshow(corr,text_auto=".2f",color_continuous_scale="RdBu_r",zmin=-1,zmax=1,title="Pearson correlation matrix")
        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig,use_container_width=True)
    else:
        st.info("At least two numeric columns are needed for relationships and correlation.")

with tabs[4]:
    st.markdown("#### Time-based analysis")
    if date_cols:
        datecol = st.selectbox("Date/time column",date_cols)
        tdf = df.copy()
        tdf[datecol] = pd.to_datetime(tdf[datecol],errors="coerce")
        tdf = tdf.dropna(subset=[datecol]).sort_values(datecol)
        if numeric:
            metric = st.selectbox("Metric",numeric,key="trend_metric")
            frequency = st.selectbox("Aggregation",["Daily","Weekly","Monthly","Quarterly","Yearly"])
            rule = {"Daily":"D","Weekly":"W","Monthly":"MS","Quarterly":"QS","Yearly":"YS"}[frequency]
            aggregated = tdf.set_index(datecol)[metric].resample(rule).agg(["mean","sum","count"]).reset_index()
            stat = st.selectbox("Statistic",["mean","sum","count"],key="trend_stat")
            fig = px.line(aggregated,x=datecol,y=stat,markers=True,title=f"{frequency} {stat} for {metric}")
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Date column found, but no numeric metric available.")
    else:
        st.info("No date column auto-detected. Date columns need at least 75% parseable values.")

with tabs[5]:
    st.markdown("#### Automated observations")
    observations=[]
    if missing_total:
        observations.append(f"**Missing data:** {missing_total:,} cells are missing ({missing_total/df.size*100:.1f}% of all cells).")
        worst=df.isna().mean().sort_values(ascending=False)
        for col,pct in worst[worst>0].head(3).items():
            observations.append(f"- `{col}` has **{pct*100:.1f}%** missing data.")
    else:
        observations.append("**Completeness:** no missing cells detected.")
    observations.append(f"**Duplicates:** {duplicates:,} duplicate rows detected." if duplicates else "**Duplicates:** no duplicate rows detected.")
    if numeric:
        constant=[c for c in numeric if df[c].nunique(dropna=True)<=1]
        if constant:
            observations.append("**Constant numeric columns:** "+", ".join(f"`{c}`" for c in constant)+".")
        skew=df[numeric].skew().sort_values(key=lambda s:s.abs(),ascending=False)
        for col,val in skew[skew.abs()>1].head(3).items():
            side="right" if val>0 else "left"
            observations.append(f"**Skew:** `{col}` is strongly {side}-skewed (skewness {val:.2f}).")
        if len(numeric)>=2:
            corr=df[numeric].corr().abs()
            np.fill_diagonal(corr.values,0)
            pairs=corr.unstack().sort_values(ascending=False)
            used=set(); top_pairs=[]
            for (a,b),value in pairs.items():
                key=tuple(sorted((a,b)))
                if a!=b and key not in used:
                    used.add(key); top_pairs.append((a,b,value))
                if len(top_pairs)>=3: break
            for a,b,value in top_pairs:
                observations.append(f"**Correlation:** `{a}` and `{b}` show absolute correlation **{value:.2f}**.")
    for item in observations:
        st.markdown(item)
    st.warning("These are exploratory clues, not proof of causation. Validate insights with domain knowledge.")

with tabs[6]:
    st.markdown("#### Export options")
    st.download_button("Download dataset CSV",df.to_csv(index=False).encode("utf-8"),"dataset_export.csv","text/csv")
    st.download_button("Download column profile CSV",profile.to_csv(index=False).encode("utf-8"),"column_profile.csv","text/csv")
    st.caption("No imputation or data transformations are applied to exported data.")

st.markdown("---")
st.caption("InsightLab · Exploratory analytics workspace · Streamlit + Pandas + Plotly")

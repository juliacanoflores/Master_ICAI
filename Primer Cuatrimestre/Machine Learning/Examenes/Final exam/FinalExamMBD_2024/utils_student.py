import pandas as pd
from sklearn.linear_model import LogisticRegression
import numpy as np
import math
from scipy.stats import norm
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.stats.diagnostic import acorr_ljungbox
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from matplotlib import cm
from sklearn.metrics import silhouette_samples

# -------------- Unsupervised learning ----------------


def plot_clusters(df, labels, feature1:str=None, feature2:str=None, centers=None, 
                  show_curves:bool=False, figsize=(12, 9), alpha_curves:float=0.5, scale=False):
    """Plot silhouette and cluster of samples 
    
    Create two plots, one with silhouette score and other with a 2D view of the cluster of df.
    If there are more than 2 features in df, 2D view is made on the first 2 PCAs space.
    labels must have the same samples as df. If there are more than 2 features in df, show_curves 
    argument make a plot assuming you are trying to cluster curve samples, indexed by rows. 
    Args:
        df (pd.core.frame.DataFrame): data.frame containing samples to be clustered
        labels (np.ndarray): cluster labels
        feature1 (str, optional): Name of the x-axis variable to create plot. Defaults to None.
        feature2 (str, optional): Name of the y-axis variable to create plot. Defaults to None.
        centers (np.ndarray, optional): cluster centers. Defaults to None.
        show_curves (bool, optional): show curve plot. Defaults to False.
        figsize (tuple, optional): Size of created figure. Defaults to (12, 9).
        alpha_curves (float, optional): alpha property of curve plot. Defaults to 0.5.
        scale (bool, optional): Scale axis in scatter plot in range [0, 1]. Defaults to False.

    Raises:
        ValueError: feature1 and feature2 must be df column names
    """
    if type(df) is not pd.core.frame.DataFrame:
        raise TypeError(f"df argument must be a pandas DataFrame, object passed is  {type(df)}")
    if df.shape[1] == 1:
        # Plot silhouette 
        # Create a subplot with 1 row and 1 columns
        _, (ax1) = plt.subplots(1, 1, figsize=figsize)
    elif df.shape[1] == 2 or not show_curves:
        # Plot silhouette and real clusters
        # Create a subplot with 1 row and 2 columns
        _, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)
    else:
        fig = plt.figure(figsize=figsize)
        ax1 = fig.add_subplot(2, 2, 3)
        ax3 = fig.add_subplot(2, 1, 1)
        ax2 = fig.add_subplot(2, 2, 4)
    
    if len(labels.shape) > 1:
        labels = np.squeeze(labels)
    # Obtain number of clusters
    n_clusters = len(np.unique(labels))
    
    # The (n_clusters+1)*10 is for inserting blank space between silhouette
    # plots of individual clusters, to demarcate them clearly.
    ax1.set_ylim([0, df.shape[0] + (n_clusters + 1) * 10])
    y_lower = 10
    
    # Compute the silhouette scores for each sample
    scaler = StandardScaler()
    X_transformed = scaler.fit_transform(X=df.values)
    pca = PCA(n_components=2,)
    X_pca = pd.DataFrame(pca.fit_transform(X_transformed), columns=['PC1','PC2'])
    sample_silhouette_values = silhouette_samples(X_transformed, labels)
    if scale:
        scalex = 1.0/(X_pca.iloc[:,0].max() - X_pca.iloc[:,0].min())
        scaley = 1.0/(X_pca.iloc[:,1].max() - X_pca.iloc[:,1].min())
        X_pca.iloc[:,0] = X_pca.iloc[:,0] * scalex
        X_pca.iloc[:,1] = X_pca.iloc[:,1] * scaley
        
        
    for i in range(n_clusters):
        # Aggregate the silhouette scores for samples belonging to
        # cluster i, and sort them
        samples_cluster = labels == i
        ith_cluster_silhouette_values = \
            sample_silhouette_values[samples_cluster]

        ith_cluster_silhouette_values.sort()

        size_cluster_i = ith_cluster_silhouette_values.shape[0]
        y_upper = y_lower + size_cluster_i

        color = cm.nipy_spectral(float(i) / n_clusters)
        ax1.fill_betweenx(np.arange(y_lower, y_upper),
                            0, ith_cluster_silhouette_values,
                            facecolor=color, edgecolor=color, alpha=0.7)

        # Label the silhouette plots with their cluster numbers at the middle
        ax1.text(-0.05, y_lower + 0.5 * size_cluster_i, str(i))

        # Compute the new y_lower for next plot
        y_lower = y_upper + 10  # 10 for the 0 samples
        if df.shape[1] == 2:
            if feature1 is None:
                feature1 = df.columns[0]
            if feature2 is None:
                feature2 = df.columns[1]
            
            if feature1 not in df.columns:
                raise ValueError(f'feature {feature1} is not in provided data')
            if feature2 not in df.columns:
                raise ValueError(f'feature {feature2} is not in provided data') 
            # 2nd Plot showing the actual clusters formed
            df_plot = df.iloc[samples_cluster,:]
            sns.scatterplot(x='X1', y='X2', data=df_plot, color=color, edgecolor='black', legend='full', ax=ax2)

            ax2.set_title("Visualization of the clustered data.")
            ax2.set_xlabel(f"Feature space for {feature1}")
            ax2.set_ylabel(f"Feature space for {feature2}")
            
            if centers is not None:
                # Draw white circles at cluster centers
                ax2.scatter(centers[:, 0], centers[:, 1], marker='o',
                            c="white", alpha=1, s=200, edgecolor='k')

                for i, c in enumerate(centers):
                    ax2.scatter(c[0], c[1], marker='$%d$' % i, alpha=1,
                                s=50, edgecolor='k')
        if df.shape[1] > 2:
            
            df_plot = X_pca.iloc[samples_cluster,:]
            sns.scatterplot(x='PC1', y='PC2', data=df_plot, color=color, edgecolor='black', legend='full', ax=ax2)

            ax2.set_title("Visualization of the clustered data.")
            ax2.set_xlabel(f"Feature space for PC1")
            ax2.set_ylabel(f"Feature space for PC2")
            
            if centers is not None:
                center_pca = pca.transform(scaler.transform(centers))
                if scale:
                    center_pca[:,0] = center_pca[:,0] * scalex
                    center_pca[:,1] = center_pca[:,1] * scaley
                    
                # Draw white circles at cluster centers
                ax2.scatter(center_pca[:, 0], center_pca[:, 1], marker='o',
                            c="white", alpha=1, s=200, edgecolor='k')

                for i, c in enumerate(center_pca):
                    ax2.scatter(c[0], c[1], marker='$%d$' % i, alpha=1,
                                s=50, edgecolor='k')

    ax1.set_title(f"Silhouette plot. Mean silhouette: {round(sample_silhouette_values.mean(),3)}")
    ax1.set_xlabel("Silhouette coefficient values")
    ax1.set_ylabel("Cluster label")

    # The vertical line for average silhouette score of all the values
    ax1.axvline(x=sample_silhouette_values.mean(), color="red", linestyle="--")

    ax1.set_yticks([])  # Clear the yaxis labels / ticks
    ax1.set_xticks([-1, -0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8, 1])
    if df.shape[1] > 2 and show_curves:
        ## Multivariate plots
        for i in range(n_clusters):
            # Aggregate the silhouette scores for samples belonging to
            # cluster i, and sort them
            samples_cluster = labels == i
            ith_cluster_silhouette_values = \
                sample_silhouette_values[samples_cluster]

            ith_cluster_silhouette_values.sort()

            size_cluster_i = ith_cluster_silhouette_values.shape[0]
            y_upper = y_lower + size_cluster_i

            color = cm.nipy_spectral(float(i) / n_clusters)
            df.iloc[samples_cluster,:].T.plot(legend=None, color=color, ax=ax3, alpha=alpha_curves)
        
    plt.suptitle(("Silhouette analysis for hierarchical clustering on sample data "
                    "with n_clusters = %d" % n_clusters),
                    fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.show()   

def biplot(score, coeff, y=None, labels: list = None):
    """Plot a biplot.

    Args:
        score (np.ndarray): Score of PCAs (n_samples x 2).
        coeff (np.ndarray): Components / loadings of PCAs (n_features x 2).
        y (pd.Series or array-like, optional): etiquetas de las muestras
            (por ejemplo, nombres de países). Defaults to None.
        labels (list, optional): nombres de las variables asociadas a los
            loadings (por ejemplo, los indicadores económicos). Defaults to None.
    """
    score = np.asarray(score)
    coeff = np.asarray(coeff)

    # Comprobaciones mínimas
    if score.shape[1] < 2:
        raise ValueError("score debe tener al menos dos componentes (PC1 y PC2).")
    if coeff.shape[1] < 2:
        raise ValueError("coeff debe tener al menos dos componentes (PC1 y PC2).")

    x_scores = score[:, 0]
    y_scores = score[:, 1]

    fig, ax = plt.subplots(figsize=(10, 8))

    # Dibujar los puntos (pueden estar casi transparentes si solo quieres texto)
    ax.scatter(x_scores, y_scores, alpha=0.0)

    # Etiquetas de las muestras (p.ej. países)
    if y is not None:
        # Convertir y a array de strings
        if hasattr(y, "values"):
            y_vals = y.values
        else:
            y_vals = np.asarray(y)
        for i, txt in enumerate(y_vals):
            ax.text(x_scores[i], y_scores[i], str(txt),
                    ha="center", va="center", fontsize=8)
    else:
        # Si no hay etiquetas, al menos muestra puntos visibles
        ax.scatter(x_scores, y_scores, alpha=0.6)

    # Escalar las flechas (loadings) para que quepan bien en el gráfico
    # Tomamos un factor en función del rango de los scores
    rangex = x_scores.max() - x_scores.min()
    rangey = y_scores.max() - y_scores.min()
    scale_x = rangex / 2.0
    scale_y = rangey / 2.0

    n_vars = coeff.shape[0]
    for i in range(n_vars):
        # Flecha desde el origen hasta (loading_x, loading_y) escalado
        ax.arrow(0, 0,
                 coeff[i, 0] * scale_x,
                 coeff[i, 1] * scale_y,
                 length_includes_head=True,
                 head_width=0.05 * max(scale_x, scale_y),
                 head_length=0.05 * max(scale_x, scale_y),
                 color="brown",
                 alpha=0.7)

        # Etiqueta de la variable al final de la flecha
        if labels is not None and i < len(labels):
            ax.text(coeff[i, 0] * scale_x * 1.15,
                    coeff[i, 1] * scale_y * 1.15,
                    str(labels[i]),
                    color="green",
                    ha="center", va="center", fontsize=9)

    # Estética parecida a la figura de ejemplo
    ax.axhline(0, color="gray", linewidth=0.5)
    ax.axvline(0, color="gray", linewidth=0.5)
    ax.set_facecolor("#e5e5e5")

    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")

    plt.tight_layout()
    plt.show()


def get_covariance_matrices(gmm):
    """
    Return a list of covariance matrices, one per component,
    regardless of covariance_type.
    """
    n_components = gmm.n_components
    n_features = gmm.means_.shape[1]
    cov_type = gmm.covariance_type
    covs = gmm.covariances_

    if cov_type == "full":
        # shape: (n_components, n_features, n_features)
        cov_mats = covs

    elif cov_type == "tied":
        # shape: (n_features, n_features) -> repeat for each component
        cov_mats = np.repeat(covs[np.newaxis, :, :], n_components, axis=0)

    elif cov_type == "diag":
        # shape: (n_components, n_features) -> diag for each component
        cov_mats = np.array([np.diag(diag_vals) for diag_vals in covs])

    elif cov_type == "spherical":
        # shape: (n_components,) -> var * I for each component
        cov_mats = np.array([var * np.eye(n_features) for var in covs])

    else:
        raise ValueError(f"Unknown covariance_type: {cov_type}")

    return cov_mats


def print_covariances(gmm):
    cov_mats = get_covariance_matrices(gmm)
    print(f"covariance_type = '{gmm.covariance_type}'")
    for k, Sigma_k in enumerate(cov_mats):
        print(f"\nComponent {k} covariance matrix:")
        print(Sigma_k)


#-----------------FORECASTING-------------------

def check_residuals(ts, lags: int = 25, bins: int = 30, figsize=(11, 4.5)):
        """
        Analyze and visualize time series residuals to determine if they are white noise.
        """

        # Convertir a Serie limpia
        if isinstance(ts, pd.DataFrame):
            ts = ts.squeeze()
        ts = pd.Series(ts).dropna()

        # Estandarizar residuos
        ts_std = (ts - ts.mean()) / ts.std()

        sns.set_style("whitegrid")
        fig = plt.figure(figsize=figsize)
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1])

        # ---  Time Series ---
        ax1 = fig.add_subplot(gs[0, 0])
        ts_std.plot(ax=ax1, color="steelblue", lw=1)
        ax1.set_title("")
        ax1.set_xlabel("")
        ax1.set_ylabel("")

        # ---  Histogram + Normal + KDE en densidad ---
        ax2 = fig.add_subplot(gs[0, 1])

        # Histograma (en densidad)
        sns.histplot(ts_std, bins=bins, stat="density", color="skyblue",
                     edgecolor="red", linewidth=1.2, alpha=0.5, ax=ax2, label="hist")

        # KDE azul
        sns.kdeplot(ts_std, color="blue", lw=2, ax=ax2)

        # Curva Normal teórica N(0,1)
        x_vals = np.linspace(-4, 4, 400)
        ax2.plot(x_vals, norm.pdf(x_vals, 0, 1), color="purple", lw=2, label="N(0,1)")

        ax2.set_title("")
        ax2.set_xlabel("")
        ax2.set_ylabel("Probability")
        ax2.legend()

        # ---  ACF ---
        ax3 = fig.add_subplot(gs[1, 0])
        plot_acf(ts_std, lags=lags, ax=ax3, zero=False)
        ax3.set_title("Autocorrelation")

        # ---  PACF ---
        ax4 = fig.add_subplot(gs[1, 1])
        plot_pacf(ts_std, lags=lags, ax=ax4, zero=False, method="ywm")
        ax4.set_title("Partial Autocorrelation")

        plt.tight_layout()
        plt.show()

        # --- Ljung–Box Test ---
        lb_test = acorr_ljungbox(ts_std, lags=[lags], return_df=True)
        p_value = lb_test["lb_pvalue"].iloc[-1]
        print("\nLjung–Box Test (lag =", lags, ")")
        print(lb_test)
        if p_value > 0.05:
            print("Fail to reject H0 → Residuals look like white noise.")
        else:
            print("Reject H0 → Residuals are likely correlated.")


def ts_display(ts, lags: int = 25, figsize=(12, 6)):
    """
    Muestra la serie temporal (50% superior) y las funciones
    de autocorrelación y autocorrelación parcial (50% inferior, lado a lado).

    Parámetros
    ----------
    ts : pandas.Series o array-like
        Serie temporal.
    lags : int, por defecto 25
        Número de retardos a mostrar.
    figsize : tuple, por defecto (12, 6)
        Tamaño total de la figura.
    """
    sns.set_style("whitegrid")

    fig = plt.figure(figsize=figsize)
    # 2 filas, 2 columnas, misma altura (50% cada fila)
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1])

    # --- Fila superior: Serie temporal ---
    ax_ts = fig.add_subplot(gs[0, :])
    ts.plot(ax=ax_ts, color="steelblue")
    ax_ts.set_title("Time Series", fontsize=12)
    ax_ts.set_xlabel("")
    ax_ts.set_ylabel("")
    ax_ts.grid(True)

    # --- Fila inferior: ACF (izquierda) y PACF (derecha) ---
    ax_acf = fig.add_subplot(gs[1, 0])
    plot_acf(ts, lags=lags, ax=ax_acf, zero=False)
    ax_acf.set_title("Autocorrelation", fontsize=11)

    ax_pacf = fig.add_subplot(gs[1, 1])
    plot_pacf(ts, lags=lags, ax=ax_pacf, zero=False, method="ywm")
    ax_pacf.set_title("Partial Autocorrelation", fontsize=11)

    plt.tight_layout()
    plt.show()


def boxcox_lambda_plot(ts, window_width: int, height=10) -> float:
    """Create plot of log(mean) vs log(sd) of time series to check if Box-Cox transformation is needed to stabilize variance.

    If linear correlation of log(mean) and log(sd) is high (>=0.6), then there is a correlation between variance and level of
    time series, not assessing the necessary condition for ARIMA to have a constant variance through all the time series. 
    In that case, Box-Cox transformation is needed to stabilize variance of the timeseries. 
    Args:
        ts (pd.core.frame.DataFrame | pd.core.series.Series): Time series to be analyzed
        window_width (int): Number of samples of the window to calculate mean and standard deviation.
        height (int): height of the figure.
        
    Raises:
        ValueError: window_width must be at least 1 to calculate mean and std
        ValueError: window_width must be less or equal length of ts

    Returns:
        float: lambda value of box-cox transformation
    """
    # Box-Cox Transformation
    if window_width < 1:
        raise ValueError('window_width must be at least 1')
    if window_width > ts.shape[0]:
        raise ValueError(f'window_width {window_width} is greater than the number of data samples provided in ts')
    fm = min(ts.values)
    if fm < 0:
        ts = pd.DataFrame(ts.values - min(ts.values) + 1, columns=ts.columns.values.tolist())
    mm  = np.zeros((ts.shape[0] - window_width + 1, ))
    sdm = np.zeros((ts.shape[0] - window_width + 1, ))
    for i in range(sdm.shape[0]):
        mm[i]  = np.log(np.mean(ts.values[i:(i + window_width)]))
        sdm[i] = np.log(np.std(ts.values[i:(i + window_width)]))
    dfm = pd.DataFrame({'log_ma': mm, 'log_sd': sdm})
    lm = LinearRegression().fit(dfm['log_ma'].values.reshape(-1, 1), dfm['log_sd'].values)
    r_value = lm.score(dfm['log_ma'].values.reshape(-1, 1), dfm['log_sd'].values)
    slope = lm.coef_[0]
    lambd = 1 - slope
    sns.jointplot(x='log_ma', y='log_sd', data=dfm, kind='reg', marginal_kws=dict(bins=15), height=height,
                joint_kws={'line_kws':{'color':'cyan'}, 'scatter_kws':{'alpha': 0.5, 'edgecolor':'black'}})
    plt.suptitle('Lambda = ' + str(round(lambd,4)) + '    R squared = ' + str(round(r_value,4)) + '    Window width = ' + str(window_width), y=1, fontsize=10)
    plt.show()
    return lambd


#---------------- REGRESSION -------------------


def PlotDataframe(df, target):
        """
        Visualize relationships between input features and a target variable in a dataframe.
        Works for both categorical and numeric features/targets, auto-selecting plot types.
        Optimized to fit all plots on screen without scrolling.

        Args:
            df (pd.DataFrame): DataFrame with features and target column.
            target (str): Column name of the target variable.
        """
        # Helper to determine categorical
        def is_categorical(col):
            return (df[col].dtype == 'object' or 
                    pd.api.types.is_categorical_dtype(df[col]) or 
                    df[col].nunique() < 12)

        target_is_cat = is_categorical(target)
        
        features = [col for col in df.columns if col != target]
        n_feats = len(features)
        
        # Calcular dimensiones óptimas para que quepa en pantalla
        screen_height = 8  # Altura máxima en pulgadas
        max_cols = 4       # Máximo de columnas para mejor visualización
        
        ncols = min(max_cols, n_feats)
        nrows = int(np.ceil((n_feats + 1) / ncols))  # +1 para el histograma de target
        
        # Ajustar tamaño de figura para que quepa en pantalla
        fig_width = min(ncols * 3.5, 16)  # Ancho máximo de 16 pulgadas
        fig_height = min(nrows * 3, screen_height)  # Altura máxima de 8 pulgadas
        
        
        fig, axes = plt.subplots(nrows, ncols, figsize=(fig_width, fig_height))
        
        # Si hay solo un subplot, axes no es un array
        if nrows == 1 and ncols == 1:
            axes = np.array([axes])
        elif nrows == 1 or ncols == 1:
            axes = axes.flatten()
        else:
            axes = axes.flatten()
        
        # Crear gráficas para cada feature
        for idx, feat in enumerate(features):
            if idx < len(axes):
                ax = axes[idx]
                if is_categorical(feat) and target_is_cat:
                    sns.countplot(x=feat, hue=target, data=df, ax=ax)
                    ax.set_title(f'{feat} vs {target}')
                    ax.tick_params(axis='x', rotation=45)
                elif is_categorical(feat):
                    sns.boxplot(x=feat, y=target, data=df, ax=ax)
                    ax.set_title(f'{feat} vs {target}')
                    ax.tick_params(axis='x', rotation=45)
                elif target_is_cat:
                    sns.boxplot(x=target, y=feat, data=df, ax=ax)
                    ax.set_title(f'{feat} vs {target}')
                else:
                    sns.regplot(x=feat, y=target, data=df, ax=ax, scatter_kws={"s": 10}, line_kws={"color":"blue"})
                    ax.set_title(f'{feat} vs {target}')
        
        # Histograma para la variable objetivo
        if n_feats < len(axes):
            ax = axes[n_feats]
            if target_is_cat:
                sns.countplot(x=target, data=df, ax=ax)
                ax.set_title(f'Frequency of {target}')
                ax.tick_params(axis='x', rotation=45)
            else:
                sns.histplot(df[target].dropna(), bins=30, kde=False, ax=ax)
                ax.set_title(f'Histogram of {target}')
        
        # Eliminar ejes vacíos
        for i in range(n_feats + 1, len(axes)):
            fig.delaxes(axes[i])
        
        plt.tight_layout()
        plt.show()

def plotModelDiagnosis(df, pred_col, y_col, figsize=(14, 10)):
        """
        Genera gráficos de diagnóstico universales para modelos de regresión.
        
        Parámetros:
        -----------
        df        : pandas.DataFrame
            DataFrame con las variables del modelo
        pred_col  : str
            Nombre de la columna con las predicciones
        y_col     : str
            Nombre de la columna con los valores reales
        figsize   : tuple
            Tamaño de la figura global
        """
        
        # Validación de columnas
        missing_cols = [c for c in [pred_col, y_col] if c not in df.columns]
        if missing_cols:
            raise ValueError(f"❌ Faltan columnas: {missing_cols}")
        
        data = df.copy()
        data['residuals'] = data[y_col] - data[pred_col]
        
        # Identificar variables
        numeric_vars = data.select_dtypes(include=np.number).drop(
            columns=[pred_col, y_col, 'residuals'], errors='ignore'
        ).columns.tolist()
        
        categorical_vars = data.select_dtypes(exclude=np.number).columns.tolist()
        
        # Calcular número de subplots
        total_plots = len(numeric_vars) + len(categorical_vars) + 3
        n_cols = 4
        n_rows = (total_plots + n_cols - 1) // n_cols  # División entera hacia arriba
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=figsize)
        axes = axes.flatten() if n_rows > 1 or n_cols > 1 else [axes]
        
        plot_idx = 0
        
        # Función auxiliar para plots comunes
        def plot_residuals(ax, x_var, data, plot_type='scatter'):
            if plot_type == 'scatter':
                sns.scatterplot(x=x_var, y='residuals', data=data, alpha=0.6, ax=ax, color='red')
                sns.regplot(x=x_var, y='residuals', data=data, scatter=False, 
                        lowess=True, color='blue', ax=ax)
            else:  # boxplot
                sns.boxplot(x=x_var, y='residuals', data=data, ax=ax, color='tomato')
            
            ax.axhline(0, color='black', linestyle='--', linewidth=1)
            ax.set_title(f"{x_var} vs residuals")
            if plot_type == 'boxplot':
                ax.tick_params(axis='x', rotation=45)
        
        # 1. Variables numéricas
        for var in numeric_vars:
            if plot_idx < len(axes):
                plot_residuals(axes[plot_idx], var, data, 'scatter')
                plot_idx += 1
        
        # 2. Variables categóricas
        for var in categorical_vars:
            if plot_idx < len(axes):
                plot_residuals(axes[plot_idx], var, data, 'boxplot')
                plot_idx += 1
        
        # 3. Gráficos especiales
        special_plots = [
            (pred_col, 'scatter', f"{pred_col} vs residuals"),
            (y_col, 'scatter', f"{y_col} vs residuals")
        ]
        
        for var, plot_type, title in special_plots:
            if plot_idx < len(axes):
                ax = axes[plot_idx]
                plot_residuals(ax, var, data, plot_type)
                ax.set_title(title)
                plot_idx += 1
        
        # 4. Histograma de residuos
        if plot_idx < len(axes):
            sns.histplot(data['residuals'], bins=30, ax=axes[plot_idx], color='tomato')
            axes[plot_idx].set_title("Histogram of residuals")
            axes[plot_idx].set_xlabel("Residuals")
            plot_idx += 1
        
        # Ocultar ejes sobrantes
        for i in range(plot_idx, len(axes)):
            axes[i].set_visible(False)
        
        plt.tight_layout()
        plt.show()

def dotplot(scores: dict, metric: str, title: str = "Scores",
           order=None, widths=0.22):
    import numpy as np
    import matplotlib.pyplot as plt

    if not isinstance(scores, dict) or len(scores) == 0:
        raise ValueError("scores debe ser {'Modelo': array_like, ...}")

    if order is None:
        labels = list(scores.keys())
    else:
        labels = [m for m in order if m in scores]

    values = [np.asarray(scores[m]).ravel() for m in labels]
    for m, arr in zip(labels, values):
        if arr.size == 0:
            raise ValueError(f"El modelo '{m}' no tiene valores.")

    h = max(3.0, 0.6 * len(labels) + 1.2)
    fig, ax = plt.subplots(figsize=(9, h))

    ax.boxplot(
        values, vert=False, labels=labels, patch_artist=True, showfliers=True,
        widths=widths,
        medianprops=dict(color="tab:orange", linewidth=1.2),
        boxprops=dict(edgecolor="0.25", linewidth=0.9, facecolor="white"),
        whiskerprops=dict(color="0.25", linewidth=0.9),
        capprops=dict(color="0.25", linewidth=0.9),
        # Outliers huecos: solo contorno
        flierprops=dict(
            marker='o', markersize=4,
            markerfacecolor='none',         # ← hace el punto hueco
            markeredgecolor="0.25",
            markeredgewidth=0.9,
            alpha=1.0
        ),
    )
    ax.set_xlabel(metric)
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)
    ax.set_axisbelow(True)

    x_min, x_max = ax.get_xlim()
    ax.set_xlim(x_min - 0.01*(x_max-x_min), x_max + 0.01*(x_max-x_min))

    fig.tight_layout()
    plt.show()

#---------------- CLASSIFICATION -------------------
import pandas as pd
from sklearn.linear_model import LogisticRegression
import numpy as np
import math
from scipy.stats import norm
import matplotlib.pyplot as plt

# Summary for Logistic Regression model from scikit
def summaryLogReg(modelpipe, X: pd.core.frame.DataFrame, y: pd.core.series.Series):
    """Summary of scikit 'LogisticRegression' models.
    
    Provide feature information of linear regression models,
    such as coefficient, standard error and p-value. It is adapted
    to stand-alone and Pipeline scikit models.
    
    Important restriction of the function is that LogisticRegression 
    must be the last step of the Pipeline.
    Args:
        model: LogisticRegression or Pipeline model
        X (pd.core.frame.DataFrame): Input variables dataframe
        y (pd.core.series.Series): Output variable series
    """
    # Select model from pipeline
        # Obtain coefficients of the model
    if type(modelpipe) is not LogisticRegression:
        model = modelpipe[len(modelpipe) - 1]  
        prep = modelpipe[len(modelpipe) - 2] 
        # Obtain names of the inputs
        try:
            coefnames = [x.split("__")[1] for x in  list(prep.get_feature_names_out())]
        except:
            coefnames = list(prep.get_feature_names_out())
    else:
        model = modelpipe  
        prep = []
        # Obtain names of the inputs
        coefnames = [column for column in X.columns]
    
    # Obtain coefficients of the model
    coefs = model.coef_[0]
    intercept = model.intercept_
    if not intercept == 0:
        coefs = np.append(intercept,coefs)
        coefnames.insert(0,'Intercept')
    # Calculate matrix of predicted class probabilities.
    # Check resLogit.classes_ to make sure that sklearn ordered your classes as expected
    predProbs = modelpipe.predict_proba(X)
    y_pred = predProbs[:,1]
    y_int = y.cat.codes.to_numpy()
    res = y_int - y_pred
    print('Deviance Residuals:')
    quantiles = np.quantile(res, [0,0.25,0.5,0.75,1], axis=0)
    quantiles = pd.DataFrame(quantiles, index=['Min','1Q','Median','3Q','Max'])
    print(quantiles.transpose())
    # Print coefficients of the model
    print('\nCoefficients:')
    coefs = pd.DataFrame(data=coefs, index=coefnames, columns=['Estimate'])
    ## Calculate std error of inputs ------------- 
    #scale if necessary and build Xdesign
    if prep:
        X_trainMOD = prep.fit_transform(X)
    else:
        X_trainMOD = X
    
    if not intercept == 0:
        X_design = np.hstack([np.ones((X.shape[0], 1)), X_trainMOD])
    else:
        X_design = X_trainMOD
    # Initiate matrix of 0's, fill diagonal with each predicted observation's variance
    V = np.diagflat(np.prod(predProbs, axis=1))
    # Covariance matrix
    covLogit = np.linalg.inv(X_design.T @ V @ X_design)
    print(coefs)
    # Std errors
    coefs['Std. Err'] = np.sqrt(np.diag(covLogit))
    # t-value
    coefs['t-value'] = coefs['Estimate'] / coefs['Std. Err']
    # P-values
    coefs['Pr(>|t|)'] = (1 - norm.cdf(abs(coefs['t-value']))) * 2
    coefs['Signif'] = coefs['Pr(>|t|)'].apply(lambda x: '***' if x < 0.001 else ('**' if x < 0.01 else ('*' if x < 0.05 else ('.' if x < 0.1 else ' '))))
    print(coefs)
    print('---\nSignif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1')
    ## AIC criterion ----------------
    # Obtain rank of the model
    rank = len(coefs)
    likelihood = y_pred * y_int + (1 - y_pred) * (1 - y_int)
    AIC = 2*rank - 2*math.log(likelihood.max())
    #print('AIC:',AIC,' (no es fiable, revisar formula de AIC)')
    return

def plotModelGridError(model, figsize=(12, 6), xscale:str="linear", xscale2:str="linear", param1:str=None, param2:str=None):
    """Plot model cross-validation error along grid of hyperparameters

    Args:
        model: model to analyze
        figsize (tuple[float, float], optional): figure of plot size. Defaults to (12, 6).
        xscale (str, optional): Scale of x-axis of first plot. Defaults to "linear".
        xscale2 (str, optional): Scale of x-axis of second plot. Defaults to "linear".
        param1 (str, optional): First parameter of the grid to analyze. Defaults to None.
        param2 (str, optional): Second parameter of the grid to analyze. Defaults to None.

    Raises:
        TypeError: No hyperparameters found in grid, grid must have some hyperparameter to create plot
    """
    cv_r = model.cv_results_
    err = cv_r["mean_test_score"]
    std = cv_r["std_test_score"]
    param_names = list(model.cv_results_.keys())
    if param1 is not None and param2 is not None:
        param_names = ["param_"+param1, "param_"+param2]
    param_keys = [s for s in param_names if "param_" in s]
    params = [s.split("param_")[1] for s in param_keys]
        
    best_params = model.best_params_
    if not param_keys:
        raise TypeError("No hyperparameters encountered in grid.")
    if len(param_keys) > 1:
        grid1 = model.cv_results_[param_keys[0]].data
        cat1 = 'num'
        if not(type(grid1[0]) == int or type(grid1[0]) == float):
            grid1 = [p for p in list(grid1)]
            cat1 = 'cat'
        param_name1 = " ".join(params[0].split("__")[1].split("_"))
        grid2 = model.cv_results_[param_keys[1]].data
        cat2 = 'num'
        if not(type(grid2[0]) == int or type(grid2[0]) == float):
            grid2 = [p  for p in list(grid2)]
            cat2 = 'cat'
        param_name2 = " ".join(params[1].split("__")[1].split("_"))

        cols        = ['cv_error', 'cv_std']
        multi_index = pd.MultiIndex.from_tuples([(p1, p2) for p1, p2 in sorted(zip(grid1, grid2))], names=[param1, param2])
        dfe         = pd.DataFrame([(e, s) for e, s in zip(err, std)], columns=cols, index=multi_index)
        # First hyperparameter
        plt.figure(figsize=figsize)
        ax = plt.gca()
        dfe.unstack(level=1)['cv_error'].plot(ax=ax, style='o-', yerr=dfe.unstack(level=1)['cv_std'])
        #reset color cycle so that the marker colors match
        ax.set_prop_cycle(None)
        #plot the markers
        sc = dfe.unstack(level=1)['cv_error'].plot(figsize=(12,8), style='o-', markersize=5, ax=ax)
        handles, labels = ax.get_legend_handles_labels()
        handles = handles[0:int(len(labels)/2)]
        labels = labels[0:int(len(labels)/2)]
        ax.legend(handles,labels,loc="lower right", title=param_name2)
        if not cat1 == 'cat':
            plt.plot(model.best_params_[params[0]], model.best_score_, marker="o", markersize=15, color="red")
        else:
            pos = list(dfe.unstack(level=1).index).index(model.best_params_[params[0]])
            plt.plot(pos, model.best_score_, marker="o", markersize=15, color="red")
        plt.title(f"Best model with {params[0]} = {str(best_params[params[0]])} and {params[1]} = {str(best_params[params[1]])} ")
        plt.xlabel(param_name1)
        plt.xscale(xscale)
        plt.show()
        # Second hyperparameter
        plt.figure(figsize=figsize)
        dfe.unstack(level=0)['cv_error'].plot(ax=plt.gca(), style='o-', yerr=dfe.unstack(level=1)['cv_std'])
        #reset color cycle so that the marker colors match
        plt.gca().set_prop_cycle(None)
        #plot the markers
        dfe.unstack(level=0)['cv_error'].plot(figsize=(12,8), style='o-', markersize=5, ax = plt.gca())
        handles, labels = plt.gca().get_legend_handles_labels()
        handles = handles[0:int(len(labels)/2)]
        labels = labels[0:int(len(labels)/2)]
        plt.gca().legend(handles,labels,loc="lower right", title=param_name1)
        if not cat2 == 'cat':
            plt.plot(model.best_params_[params[1]], model.best_score_, marker="o", markersize=15, color="red")
        else:
            pos = list(dfe.unstack(level=0).index).index(model.best_params_[params[1]])
            plt.plot(pos, model.best_score_, marker="o", markersize=15, color="red")
        plt.title(f"Best model with {params[0]} = {str(best_params[params[0]])} and {params[1]} = {str(best_params[params[1]])} ")
        plt.xlabel(param_name2)
        plt.xscale(xscale2)
        plt.show()
    else:
        grid=model.cv_results_[param_keys[0]].data
        if not(type(grid[0]) == int or type(grid[0]) == float):
            grid = [p for p in list(grid)]
        param_name= " ".join(params[0].split("__")[1].split("_"))
        
        plt.figure(figsize=figsize)
        plt.errorbar(grid, err, yerr=std, linestyle="None", ecolor='lightblue')
        plt.plot(grid, err, marker="o", markersize=10, c='lightblue')
        plt.plot(model.best_params_[params[0]], model.best_score_, marker="o", markersize=15, color="red")
        plt.title(f"Best model with {params[0]} = {str(best_params[params[0]])} ")
        plt.xlabel(param_name)
        plt.xscale(xscale)
        plt.show()
    return

# Import necessary modules
from turtle import pos
import numpy as np
import math
import pandas as pd
from scipy.stats import norm, binomtest
from statsmodels.stats import contingency_tables as cont_tab
import seaborn as sns
import itertools 
from numpy.matlib import repmat
import matplotlib.pyplot as plt
import warnings
import sklearn.metrics as mtrs
import matplotlib.collections 
import numbers
import six
from sklearn.calibration import calibration_curve
import matplotlib.lines as mlines
from sklearn.linear_model import LogisticRegression
# from sklearn.inspection import DecisionBoundaryDisplay

# Summary for Logistic Regression model from scikit
def summaryLogReg(modelpipe, X: pd.core.frame.DataFrame, y: pd.core.series.Series):
    """Summary of scikit 'LogisticRegression' models.
    
    Provide feature information of linear regression models,
    such as coefficient, standard error and p-value. It is adapted
    to stand-alone and Pipeline scikit models.
    
    Important restriction of the function is that LogisticRegression 
    must be the last step of the Pipeline.
    Args:
        model: LogisticRegression or Pipeline model
        X (pd.core.frame.DataFrame): Input variables dataframe
        y (pd.core.series.Series): Output variable series
    """
    # Select model from pipeline
        # Obtain coefficients of the model
    if type(modelpipe) is not LogisticRegression:
        model = modelpipe[len(modelpipe) - 1]  
        prep = modelpipe[len(modelpipe) - 2] 
        # Obtain names of the inputs
        try:
            coefnames = [x.split("__")[1] for x in  list(prep.get_feature_names_out())]
        except:
            coefnames = list(prep.get_feature_names_out())
    else:
        model = modelpipe  
        prep = []
        # Obtain names of the inputs
        coefnames = [column for column in X.columns]
    
    # Obtain coefficients of the model
    coefs = model.coef_[0]
    intercept = model.intercept_
    if not intercept == 0:
        coefs = np.append(intercept,coefs)
        coefnames.insert(0,'Intercept')
    # Calculate matrix of predicted class probabilities.
    # Check resLogit.classes_ to make sure that sklearn ordered your classes as expected
    predProbs = modelpipe.predict_proba(X)
    y_pred = predProbs[:,1]
    y_int = y.cat.codes.to_numpy()
    res = y_int - y_pred
    print('Deviance Residuals:')
    quantiles = np.quantile(res, [0,0.25,0.5,0.75,1], axis=0)
    quantiles = pd.DataFrame(quantiles, index=['Min','1Q','Median','3Q','Max'])
    print(quantiles.transpose())
    # Print coefficients of the model
    print('\nCoefficients:')
    coefs = pd.DataFrame(data=coefs, index=coefnames, columns=['Estimate'])
    ## Calculate std error of inputs ------------- 
    #scale if necessary and build Xdesign
    if prep:
        X_trainMOD = prep.fit_transform(X)
    else:
        X_trainMOD = X
    
    if not intercept == 0:
        X_design = np.hstack([np.ones((X.shape[0], 1)), X_trainMOD])
    else:
        X_design = X_trainMOD
    # Initiate matrix of 0's, fill diagonal with each predicted observation's variance
    V = np.diagflat(np.prod(predProbs, axis=1))
    # Covariance matrix
    covLogit = np.linalg.inv(X_design.T @ V @ X_design)
    print(coefs)
    # Std errors
    coefs['Std. Err'] = np.sqrt(np.diag(covLogit))
    # t-value
    coefs['t-value'] = coefs['Estimate'] / coefs['Std. Err']
    # P-values
    coefs['Pr(>|t|)'] = (1 - norm.cdf(abs(coefs['t-value']))) * 2
    coefs['Signif'] = coefs['Pr(>|t|)'].apply(lambda x: '***' if x < 0.001 else ('**' if x < 0.01 else ('*' if x < 0.05 else ('.' if x < 0.1 else ' '))))
    print(coefs)
    print('---\nSignif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1')
    ## AIC criterion ----------------
    # Obtain rank of the model
    rank = len(coefs)
    likelihood = y_pred * y_int + (1 - y_pred) * (1 - y_int)
    AIC = 2*rank - 2*math.log(likelihood.max())
    #print('AIC:',AIC,' (no es fiable, revisar formula de AIC)')
    return
    
def expandgrid(*itrs):
    product = list(itertools.product(*itrs))
    return {'Var{}'.format(i+1):[x[i] for x in product] for i in range(len(itrs))}

def plot2DClass(X: pd.core.frame.DataFrame, y: pd.core.series.Series, model, var1:str, var2:str, selClass:str=None, np_grid=200, figsize=(10,10)):
    """Create plots focused on explaining classification model performance

    Plots created by this function tries to show how the model classifies
    samples in X in 2D plots.
    Args:
        X (pd.core.frame.DataFrame): dataframe containing input variables
        y (pd.core.series.Series): series containing output variable
        model: Classification model to be analyzed
        var1 (str): name of the variable of the x-axis in the plots
        var2 (str): name of the variable of the y-axis in the plots
        selClass (str, optional): Positive class of the output variable Defaults to None.
        np_grid (int, optional): number of points of the grid in first and second plot when 
        using only two input variables. Defaults to 200.
        figsize (tuple, optional): size of figure. Defaults to (10,10).

    Raises:
        ValueError: X must have at least 2 input variables
        ValueError: var1 and var2 must be column names of X
    """
    if X.shape[1] < 2:
        raise ValueError("X must have at least 2 input variables")      #X tiene que tener al menos dos variables de entrada, sino para ejecución. 
    if isinstance(X, pd.DataFrame):                                     #Comprueba que X es un DataFrame de Pandas.
        c_names = [column for column in X.columns]                      #Lista con los nombres de las columnas de X.
        if any(not elem in c_names for elem in [var1, var2]):           #Comprueba que var1 y var2 están en los nombres de las columnas de X.
            nelems = [not elem in c_names for elem in [var1, var2]]
            err_str = " and ".join(list(itertools.compress([var1,var2], nelems))) + ' could not be found in X.' #Mensaje de que no se ha podido encontrar var1 o var2 en X.
            raise ValueError(err_str)                                                                           #Para ejecución.

    # Predict input data
    df = X.copy()
    try:
        df['pred'] = model.predict(X)           #Intenta predecir las clases de X usando el modelo (suponiendo que el modelo soporta DataFrames).
    except:
        df['pred'] = model.predict(X.values)    #Si falla, usa lo X.values, que convierte el DataFrame en una array de numpy, para ver si el modelo lo soporta.
    output_name = y.name                        #Nombre de la variable de salida (y). Ej: 'Y'
    # Check positive class
    if selClass is None:                        #si selClass no está definida (None)
        selClass = y.unique()[0]                #selClass se inicializa con el primer valor único de y.
        warnings.warn('The first level of the output would be use as positive class', category=UserWarning)
    selClass = str(selClass)
    if len(df.columns) == 3:                                                #Si df tiene 3 columnas (X1, X2 y la predicción)
        np_X1 = np.linspace(df[var1].min(), df[var1].max(), np_grid)
        np_X2 = np.linspace(df[var2].min(), df[var2].max(), np_grid)
        X, Y = np.meshgrid(np_X1, np_X2)                                    #Genera un par de matrices que al combinarse forman una cuadrícula 2D.
        # grid_X1_X2 = pd.DataFrame(CT.expandgrid(np_X1, np_X2))
        palette = {y.unique()[0]:'C0', y.unique()[1]:'C1'}                  #Asigna colores a la clases de y.   
        grid_X1_X2 = pd.DataFrame(np.c_[X.ravel(), Y.ravel()], columns=[var1,var2])  #Crea un DataFrame combinando las coordenadas de X e Y en una sola tabla. 
        # Predict each point of the grid
        try:
            grid_X1_X2['pred'] = model.predict(grid_X1_X2)                  #Vuelve a predecir las clases de cada punto de la cuadrícula.
        except:
            grid_X1_X2['pred'] = model.predict(grid_X1_X2.values)
        grid_X1_X2.columns = [var1, var2, output_name]                       #Renombra las columnas del DataFrame.
        # Obtain probabilites of the model in the grid and add to the grid data frame
        # Obtain probabilities of the model in the grid and add to the grid data frame
        try:
            probabilities = model.predict_proba(grid_X1_X2[[var1, var2]])
        except:
            probabilities = model.predict_proba(grid_X1_X2[[var1, var2]].values)

        # Obtener índice de la clase positiva seleccionada
        class_index = list(model.classes_).index(selClass)

        # Añadir las probabilidades al dataframe
        grid_X1_X2 = grid_X1_X2.join(pd.DataFrame(np.round(probabilities, 2)))

        # Etiquetar columnas con nombres de las clases reales del modelo
        grid_X1_X2.columns = [var1, var2, output_name] + [
            '_'.join(['prob', str(lev)]) for lev in model.classes_
        ]

        # Usar la probabilidad correcta (correspondiente a selClass)
        grid_X1_X2['prob'] = probabilities[:, class_index]

        # Classification of input space
        
        _, axes = plt.subplots(2, 2, figsize=figsize)               #Preaparar un lienzo para 4 gráficos (2 filas y 2 columnas, de tamaño figsize). 
        #Devuelve _ (convención Python para indicar que no se usa la variable) y axes (array que contiene cada subgráfico. Se accede axes[0][0], axes[1][1], etc).
        
    
        #Primer gráfico de dispersión (scatter plot) en el primer subgráfico (axes[0,0]).
        sns.scatterplot(x=var1, y=var2, hue=output_name, palette=palette, ax=axes[0, 0], data=grid_X1_X2).set_title('Classification of input space')
        handles,labels = axes[0, 0].get_legend_handles_labels()     #Obtiene los handles (elementos gráficos) y etiquetas de la leyenda del gráfico.
        handles = [l for _, l in sorted(zip(labels, handles))]
        labels = sorted(labels)
        axes[0, 0].legend(handles,labels)                        #Los ordena y añade la leyenda al gráfico.
        # DecisionBoundaryDisplay.from_estimator(
        #     model,
        #     X,
        #     cmap=plt.cm.RdYlBu,
        #     response_method="predict",
        #     ax=ax,
        #     xlabel=var1,
        #     ylabel=var2,
        # )
        # Probabilities estimated for input space

        #Segundo gráfico de dispersión con probabilidades en el axes[0,1]
        y_prob = grid_X1_X2['prob'].to_numpy().reshape(np_grid,np_grid)         #Convierte la columna de prob en un np array y lo redimensiona a una matriz de tamaño (np_grid, np_grid).
        sns.scatterplot(x=var1, y=var2, hue='prob', data=grid_X1_X2, palette=sns.color_palette("Blues", as_cmap=True), ax=axes[0, 1]).set_title(' '.join(["Probabilities estimated for input space, class:",selClass]))
        #En lugar de graficar por clase, grafica por probabilidad de la clase positiva (selClass). as_cmap=True para que use un mapa de colores continuo (degradado), en vez de una lista de colores por categorías.
        

        # Classification results

        #Tercer gráfico de dispersión (axes[1,0]) con los resultados de la clasificación.       #axis = 1 es para concatenar df poniendo uno al lado del otro. Si fuera axis=0 sería uno debajo del otro.
        df2 = pd.concat([df.reset_index(),interaction(y, df['pred']).reset_index()], axis=1)    #reset.index para resetear los indices de ambos df y coincidan al juntarlos.
        del df2['index']        #Al resetar el índice, se crea una columna 'index' que hay que eliminar.
        #hay una columna 'inter' que indica si la predicción es correcta o no (la que hemos concatenado a df). 
        sns.scatterplot(x=var1, y=var2, hue='inter', data= df2, ax=axes[1, 0]).set_title(' '.join(["Classification results, class:", selClass]))
        
        #Cuarto gráfico de dispersión (axes[1,1]) con las clases y las líneas de contorno de probabilidad.
        df[output_name] = y
        sns.scatterplot(x=var1, y=var2, hue=output_name, palette=palette, data=df, ax=axes[1, 1]).set_title(' '.join(['Classes and estimated probability contour lines for class:', selClass]))
        #Se utiliza X e Y (matrices de la cuadrícula) y y_prob (matriz de probabilidades) para dibujar las líneas de contorno en el gráfico.
        cnt = plt.contour(X, Y, y_prob, colors='black')
        plt.clabel(cnt, inline=True, fontsize=8)    #Añade etiquetas a las líneas de contorno.
        axes[1, 1].legend(handles,labels)   #Añade la leyenda al gráfico.
        plt.tight_layout(pad=4.0)       #Ajusta el espaciado entre los subgráficos para que no se solapen.
        plt.show()
    else:
        df[output_name] = y
        # Classification results
        df2 = pd.concat([df.reset_index(),interaction(y, df['pred']).reset_index()], axis=1)
        plt.subplot(121)
        sns.scatterplot(x=var1, y=var2, hue='inter', data=df2).set_title('Classification of input space')        
        plt.subplot(122)
        df[output_name] = y
        sns.scatterplot(x=var1, y=var2, hue=output_name, data=df).set_title(' '.join(['Classes and estimated probability contour lines for class:', selClass]))
        plt.tight_layout(pad=4.0)
        plt.show()
    return


def interaction(var1, var2, returntype='Series'):
    dVar1 = pd.get_dummies(var1)
    dVar2 = pd.get_dummies(var2)
    names1 = dVar1.columns[np.concatenate(repmat(np.arange(len(dVar1.columns)), len(dVar2.columns), 1).transpose())]
    names2 = dVar2.columns[np.concatenate(repmat(np.arange(len(dVar2.columns)), 1, len(dVar1.columns)).transpose())]
    namesdef = ["_".join([str(name1),str(name2)]) for name1, name2 in zip(names1, names2)]
    inter = pd.DataFrame(np.multiply(dVar1.iloc[:, np.concatenate(repmat(np.arange(len(dVar1.columns)), len(dVar2.columns), 1).transpose())].to_numpy(), dVar2.iloc[:, np.concatenate(repmat(np.arange(len(dVar2.columns)), 1, len(dVar1.columns)).transpose())].to_numpy()), columns = namesdef)
    if returntype == 'Series':
        return pd.Series(inter.idxmax(axis=1), name='inter')
    else:
        return inter

def confusion_matrix(y_true:pd.core.series.Series, y_pred:pd.core.series.Series, labels, sample_weight=None, normalize:bool=True):
    """Calculate confusion matrix and classification metrics

    Args:
        y_true (pd.core.series.Series): Series containing true values of output
        y_pred (pd.core.series.Series): Series containing predicted values of output
        labels [str,str,str,...]: String vector of output categories
        sample_weight ([int, int, ...], optional): Weights assigned to output samples in training process. Defaults to None.
        normalize (bool, optional): normalize classification metrics when possible. Defaults to True.
    """

    # Calculate confusion matrix
    print('Confusion Matrix and Statistics\n\t   Prediction')
    # if labels is None:
    #     labels = list(y_true.unique())
    cm = mtrs.confusion_matrix(y_true, y_pred, labels=labels, sample_weight=sample_weight, normalize=None)
    cm_df = pd.DataFrame(cm, columns=labels)
    cm_df = pd.DataFrame(labels, columns=['Reference']).join(cm_df)
    print(cm_df.to_string(index=False))
    # Calculate metrics depending on type of classification, multiclass or binary
    try:   
        if len(y_true.unique()) == 2: # binary
            average = 'binary'
        else: # multiclass
            average = 'macro'     
    except:
        if len(np.unique(y_true)) == 2: # binary
            average = 'binary'
        else: # multiclass
            average = 'macro'
            
    # Calculate accuracy
    acc = mtrs.accuracy_score(y_true, y_pred, normalize=normalize, sample_weight=sample_weight)
    # Calculate No Information Rate
    combos = np.array(np.meshgrid(y_pred, y_true)).reshape(2, -1)
    noi = mtrs.accuracy_score(combos[0], combos[1], normalize=normalize, sample_weight=sample_weight)
    # Calculate p-value Acc > NIR
    res = binomtest(cm.diagonal().sum(), cm.sum(), max(pd.DataFrame(cm).apply(sum,axis=1)/cm.sum()),'greater').pvalue
    # Calculate P-value mcnemar test
    MCN_pvalue = cont_tab.mcnemar(cm).pvalue
    # Calculate Kappa
    Kappa = mtrs.cohen_kappa_score(y_true, y_pred, labels=labels, sample_weight=sample_weight)
    # Obtain positive label
    pos_label = labels[1]
    # Calculate precision
    precision = mtrs.precision_score(y_true, y_pred, labels=labels, pos_label=pos_label, average=average, sample_weight=sample_weight)
    # Calculate recall 
    recall = mtrs.recall_score(y_true, y_pred, labels=labels, pos_label=pos_label, average=average, sample_weight=sample_weight)
    # Calculate F1 score
    F_score = mtrs.f1_score(y_true, y_pred, labels=labels, pos_label=pos_label, average=average, sample_weight=sample_weight)
    # Calculate balanced accuracy
    Balanced_acc = mtrs.balanced_accuracy_score(y_true, y_pred, sample_weight=sample_weight)
    if average == 'binary': # binary
        # Calculate sensitivity, specificity et al
        TP = cm[1,1]
        TN = cm[0,0]
        FP = cm[0,1]
        FN = cm[1,0]
        sens = TP / (TP + FN)
        spec = TN / (TN + FP)
        Prevalence = (TP + FN) / (TP + TN + FP + FN)
        Detection_rate = TP / (TP + TN + FP + FN)
        Detection_prevalence = (TP + FP) /  (TP + TN + FP + FN)
        
        
        # print all the measures
        out_str = '\nAccuracy: ' + str(round(acc,2)) + '\n' + \
        'No Information Rate: ' + str(round(noi,2)) + '\n' + \
        'P-Value [Acc > NIR]: ' + str(round(res,2)) + '\n' + \
        'Kappa: ' + str(round(Kappa,2)) + '\n' + \
        'Mcnemar\'s Test P-Value: ' + str(round(MCN_pvalue,2)) + '\n' + \
        'Sensitivity: ' + str(round(sens,2)) + '\n' + \
        'Specificity: ' + str(round(spec,2)) + '\n' + \
        'Precision: ' + str(round(precision,2)) + '\n' + \
        'Recall: ' + str(round(recall,2)) + '\n' + \
        'Prevalence: ' + str(round(Prevalence,2)) + '\n' + \
        'Detection Rate: ' + str(round(Detection_rate,2)) + '\n' + \
        'Detection prevalence: ' + str(round(Detection_prevalence,2)) + '\n' + \
        'Balanced accuracy: ' + str(round(Balanced_acc,2)) + '\n' + \
        'F1 Score: ' + str(round(F_score,2)) + '\n' + \
        'Positive label: ' + str(pos_label) 
    else: # multiclass
                # print all the measures
        out_str = '\nAccuracy: ' + str(round(acc,2)) + '\n' + \
        'No Information Rate: ' + str(round(noi,2)) + '\n' + \
        'P-Value [Acc > NIR]: ' + str(round(res,2)) + '\n' + \
        'Kappa: ' + str(round(Kappa,2)) + '\n' + \
        'Mcnemar\'s Test P-Value: ' + str(round(MCN_pvalue,2)) + '\n' + \
        'Precision: ' + str(round(precision,2)) + '\n' + \
        'Recall: ' + str(round(recall,2)) + '\n' + \
        'Balanced accuracy: ' + str(round(Balanced_acc,2)) + '\n' + \
        'F1 Score: ' + str(round(F_score,2))  + '\n' + \
        'Positive label: ' + str(pos_label) 
    print(out_str)
        

def make_segments(x, y):
    '''
    Create list of line segments from x and y coordinates,
    in the correct format for LineCollection:
    an array of the form
    numlines x (points per line) x 2 (x and y) array
    '''

    points = np.array([x, y]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)

    return segments


def colorline(x, y, z=None, axes=None,
            cmap=plt.get_cmap('coolwarm'),
            norm=plt.Normalize(0.0, 1.0), linewidth=3, alpha=1.0,
            **kwargs):
    '''
    Plot a colored line with coordinates x and y
    Optionally specify colors in the array z
    Optionally specify a colormap, a norm function and a line width
    '''

    # Default colors equally spaced on [0,1]:
    if z is None:
        z = np.linspace(0.0, 1.0, len(x))

    # Special case if a single number:
    if isinstance(z, numbers.Real):
        z = np.array([z])

    z = np.asarray(z)

    segments = make_segments(x, y)
    lc = matplotlib.collections.LineCollection(
        segments, array=z, cmap=cmap, norm=norm,
        linewidth=linewidth, alpha=alpha, **kwargs
    )

    if axes is None:
        axes = plt.gca()

    axes.add_collection(lc)
    axes.autoscale()

    return lc


def plot_roc(tpr, fpr, thresholds, subplots_kwargs=None,
            label_every=None, label_kwargs=None,
            fpr_label='False Positive Rate',
            tpr_label='True Positive Rate',
            luck_label='Luck',
            title='Receiver operating characteristic',
            **kwargs):

    if subplots_kwargs is None:
        subplots_kwargs = {}

    figure, axes = plt.subplots(1, 1, **subplots_kwargs)

    if 'lw' not in kwargs:
        kwargs['lw'] = 1

    axes.plot(fpr, tpr, **kwargs)

    if label_every is not None:
        if label_kwargs is None:
            label_kwargs = {}

        if 'bbox' not in label_kwargs:
            label_kwargs['bbox'] = dict(
                boxstyle='round,pad=0.5', fc='yellow', alpha=0.5,
            )

        for k in six.moves.range(len(tpr)):
            if k % label_every != 0:
                continue

            threshold = str(np.round(thresholds[k], 2))
            x = fpr[k]
            y = tpr[k]
            axes.annotate(threshold, (x, y), **label_kwargs)

    if luck_label is not None:
        axes.plot((0, 1), (0, 1), '--', color='Gray')

    lc = colorline(fpr, tpr, thresholds, axes=axes)
    figure.colorbar(lc)

    axes.set_xlim([-0.05, 1.05])
    axes.set_ylim([-0.05, 1.05])

    axes.set_xlabel(fpr_label)
    axes.set_ylabel(tpr_label)

    axes.set_title(title)

    # axes.legend(loc="lower right")

    return figure, axes

def plotClassPerformance(y: pd.core.series.Series, prob_est: pd.core.frame.DataFrame, selClass:str=None, figsize=(10,5)):
    """Create plots associated to model classification performance based on output assigned probabilities.

    Args:
        y (pd.core.series.Series): Series containing true values of output 
        prob_est (pd.core.frame.DataFrame): Dataframe containing predicted categories probabilities of output
        selClass (str, optional): Positive class of the output. Defaults to None.
        figsize (Tuple[float, float], optional): Size of plot figures. Defaults to (10,5).
    """
    if selClass is None:
        try:
            selClass = y.cat.categories[1]
        except:
            selClass = y.unique()[0]
        warnings.warn('The first level of the output would be use as positive class', category=UserWarning)
    try:
        categories = y.cat.categories
    except:
        categories = y.unique()
        
    if len(categories) == 2:
        if not (prob_est.shape[1] == 1):
            try:
                prob_est = prob_est[:,y.cat.categories == selClass]
            except:
                prob_est = prob_est[:,y.unique() == selClass]
        # Calibration plot
        # Use cuts for setting the number of probability splits
        try:
            points_y, points_x = calibration_curve(y, prob_est, n_bins=10)
        except:
            points_y, points_x = calibration_curve(y.values, prob_est, pos_label=selClass, n_bins=10)
        fig, ax = plt.subplots(figsize=figsize)
        plt.plot(points_x, points_y, marker='o', linewidth=1, label='model')
        # reference line, legends, and axis labels
        line = mlines.Line2D([0, 1], [0, 1], color='black')
        transform = ax.transAxes
        line.set_transform(transform)
        ax.add_line(line)
        fig.suptitle('Plot 1/4: Calibration plot')
        ax.set_xlabel('Predicted probability')
        ax.set_ylabel('True probability in each bin')
        plt.show()
        
        selClassTitle = str(selClass)
        
        # Probability histograms
        try:
            output_name = y.name
        except:
            output_name = 'Output'
        df = pd.DataFrame(y, columns=[output_name])
        df['prob_est'] = prob_est
        sns.set(style ="ticks")
        d = {'color': ['r', 'b']}
        g = sns.FacetGrid(df, col=output_name, hue=output_name, hue_kws=d, 
                        margin_titles=True, 
                        height=figsize[1], 
                        aspect=figsize[0]/(2*figsize[1]))
        bins = np.linspace(0, 1, 10)
        g.map(plt.hist, "prob_est", bins=bins)
        plt.subplots_adjust(top=0.8)
        g.fig.suptitle('Plot 2/4: Probability of Class ' + selClassTitle) # can also get the figure from plt.gcf() 

        # calculate roc curve
        fpr, tpr, thresholds = mtrs.roc_curve(y, prob_est, pos_label=selClass)
        roc_auc = mtrs.auc(fpr, tpr)
        
        plot_roc(tpr, fpr, thresholds,
                subplots_kwargs={'figsize': figsize},
                title = 'Plot 3/4: ROC, Area under the ROC curve: ' + str(round(roc_auc,3)))

        y_true = y == selClass
        accuracy_scores = []
        for thresh in thresholds:
            accuracy_scores.append(mtrs.accuracy_score(y_true, [1 if m > thresh else 0 for m in prob_est]))
        
        accuracy_scores = np.array(accuracy_scores)

        _, ax = plt.subplots(figsize=figsize)
        ax.plot(thresholds, accuracy_scores, color='navy')
        ax.set_xlim([0.0, 1.0])
        ax.set_title('Plot 4/4: Accuracy across possible cutoffs')

def calibration_plot(real, estimations, figsize=(10,10)):
    """Calibration plot for each of the predictions created

    Args:
        real (pd.core.series.Series): Series containing true values of output
        estimations (pd.core.frame.DataFrame): Dataframe containing predicted values of output by models
        figsize (tuple): size of the figure. Defaults to (10, 10).
    """
    fig, ax = plt.subplots(figsize=figsize)
    for col in estimations.columns:
        try:
            y, x = calibration_curve(real, estimations.loc[:,col], n_bins=10)
        except:
            y, x = calibration_curve(real, estimations.loc[:,col], pos_label=real.cat.categories[1], n_bins=10)
        # only these two lines are calibration curves
        plt.plot(x, y, marker='o', linewidth=1, label=col)

        
    # reference line, legends, and axis labels
    line = mlines.Line2D([0, 1], [0, 1], color='black')
    transform = ax.transAxes
    line.set_transform(transform)
    ax.add_line(line)
    fig.suptitle('Calibration plot for Titanic data')
    ax.set_xlabel('Predicted probability')
    ax.set_ylabel('True probability in each bin')
    plt.legend()
    plt.show()

def roc_curve(real, estimations, selClass:str, figsize=(10,10), fpr_label='False Positive Rate', tpr_label='True Positive Rate', title='Receiver operating characteristic (ROC)'):
    """ROC plot for each of the predictions created

    Args:
        real (pd.core.series.Series): Series containing true values of  output
        estimations (pd.core.frame.DataFrame): Dataframe containing predicted values of output by models
        selClass (str): Positive class of the output
        figsize (tuple, optional): Size of figure. Defaults to (10, 10).
        fpr_label (str, optional): Label of fpr axis (x-axis). Defaults to 'False Positive Rate'.
        tpr_label (str, optional): Label of trp axis (y-axis). Defaults to 'True Positive Rate'.
        title (str, optional): title of ROC plot. Defaults to 'Receiver operating characteristic (ROC)'.
    """
    fig, ax = plt.subplots(figsize=figsize)
    for col in estimations.columns:
        fpr, tpr, thresholds = mtrs.roc_curve(real, estimations.loc[:,col], pos_label=selClass)
        # only these two lines are calibration curves
        ax.plot(fpr, tpr, linewidth=1, label=col)
        print('Area under the ROC curve of', col,':', round(mtrs.auc(fpr, tpr), 3))
    ax.plot((0, 1), (0, 1), '--', color='Gray')
    ax.set_xlim([-0.05, 1.05])
    ax.set_ylim([-0.05, 1.05])

    ax.set_xlabel(fpr_label)
    ax.set_ylabel(tpr_label)

    ax.set_title(title)

    ax.legend(loc="lower right")
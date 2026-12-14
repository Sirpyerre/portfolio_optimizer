# Metodología de optimización

La API estima el retorno y el riesgo de una asignación estática a partir de
retornos diarios históricos en formato decimal. Por ejemplo, 0.01 equivale
al 1 %. Las estimaciones describen la muestra empleada y no garantizan
rendimientos futuros.

Para cada activo se estima la media aritmética diaria. La covarianza muestral
usa todas las observaciones completas compartidas por los activos y el
denominador T−1. Ambas magnitudes se anualizan por 252. Para un vector de pesos
w, el retorno esperado es el producto de w con la media anual. La varianza es
la forma cuadrática de la covarianza anual y la volatilidad es su raíz cuadrada.
El retorno anual es una estimación aritmética. Los pesos, los retornos y la
volatilidad se expresan en decimal y la varianza en unidades de retorno al cuadrado.
Para verificar la respuesta sin estimar una matriz, calcula el retorno diario de
la cartera como la suma de los retornos de cada activo multiplicados por su peso.
Multiplica la media diaria por 252 y la desviación estándar muestral por √252.

La API maximiza el retorno esperado con inversión completa y pesos en
[0, max_weight]. El parámetro risk_level limita la volatilidad anualizada
en decimal. Por ejemplo, 0.15 permite hasta 15 %. Un máximo de cero solo
admite una cartera de volatilidad cero, dentro de la tolerancia numérica.
El servicio comprueba las restricciones y la optimalidad antes de responder.
Si se demuestra que no existe una cartera factible, devuelve HTTP 422. Una
resolución numérica inconclusa devuelve un error de optimización.

La respuesta exitosa incluye un único mapa optimal_portfolio con todos los
tickers y sus pesos decimales. La API conserva los pesos cero y verifica de
forma interna las métricas con el vector que se serializa.

Si el número de observaciones completas es menor o igual al número de activos,
la covarianza centrada tiene rango deficiente. Incluso con más observaciones,
correlaciones altas o retornos constantes pueden reducir el rango. Las
estimaciones de la muestra pueden ser inestables y el óptimo puede no ser único.
Consulte la [política numérica](../specs/001-portfolio-optimization-api/research.md)
para los criterios de aceptación y los casos analíticos.

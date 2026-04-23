from flask import Flask, jsonify, Response
from ..components.news_aggregator import NewsAggregator
from ..components.source_connector import PlatformAConnector, PlatformBConnector, PlatformCConnector


class WebServer:
    """HTTP presentation layer — wraps Flask and exposes the /latest endpoint.

    Sequence (mirrors communication diagram):
      Client → WebServer → NewsAggregator → (cache check) → SourceConnectors
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 5000):
        self._host = host
        self._port = port
        self._app = Flask(__name__)
        self._aggregator = self._build_aggregator()
        self._register_routes()

    def _build_aggregator(self) -> NewsAggregator:
        aggregator = NewsAggregator()
        aggregator.add_source(PlatformAConnector())
        aggregator.add_source(PlatformBConnector())
        aggregator.add_source(PlatformCConnector())
        return aggregator

    def _register_routes(self) -> None:
        self._app.add_url_rule("/latest", "latest", self._handle_latest)

    def _handle_latest(self) -> Response:
        articles = self._aggregator.fetch_aggregated_news()
        payload = [a.to_dict() for a in articles]
        return jsonify({"articles": payload, "count": len(payload)})

    def run(self) -> None:
        self._app.run(host=self._host, port=self._port, debug=False)

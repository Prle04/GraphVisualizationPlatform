from abc import abstractmethod, ABC
from ..model import Graph


class Plugin(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def identifier(self) -> str:
        pass


class DataSourcePlugin(Plugin):
    @abstractmethod
    def load(self, **kwargs) -> Graph:
        pass

class VisualizationPlugin(Plugin):
    @abstractmethod
    def visualize(self, graph: Graph, svg_id: str = "d3_svg") -> str:
        pass
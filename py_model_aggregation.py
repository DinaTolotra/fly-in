from py_model_base import Hub


class HubList:
    def __init__(self, hubs: list[Hub], start_hub: Hub, end_hub: Hub) -> None:
        self._data = hubs
        self._start_hub = start_hub
        self._end_hub = end_hub
        self._start_hub.max_drone = float("inf")
        self._end_hub.max_drone = float("inf")

    def __len__(self) -> int:
        return len(self.data)

    @property
    def data(self) -> list[Hub]:
        return self._data

    @property
    def start_hub(self) -> Hub:
        return self._start_hub

    @property
    def end_hub(self) -> Hub:
        return self._end_hub

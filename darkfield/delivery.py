class Delivery:
    def __init__(self, port):
        self.port = port

    def publish(self, sample):
        slot = sample.number % 4
        self.port.fill(slot, sample)
        self.port.words.write(0, sample.number * 4 + slot)
        self.port.receipt()
        return sample.number

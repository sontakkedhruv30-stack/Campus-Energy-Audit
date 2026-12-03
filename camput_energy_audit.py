import datetime
import statistics
import functools


# 1. DECORATOR FOR AUDIT LOGGING
def audit_logger(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(
            f"[AUDIT] Running {func.__name__} "
            f"at {datetime.datetime.now()}"
        )
        return func(*args, **kwargs)

    return wrapper


# 2. OOP & DATA STRUCTURES
class EnergySensor:

    def __init__(self, block_name, threshold_kwh):
        self.block_name = block_name
        self.threshold_kwh = threshold_kwh

        # Instance-specific list prevents shared data
        self.all_readings = []

    def ingest_data(self, raw_data):
        """
        Accept valid readings:
        - Hour must be between 0 and 23.
        - kWh must not be negative.
        """

        for entry in raw_data:

            # Validate tuple structure
            if not isinstance(entry, (tuple, list)) or len(entry) != 2:
                continue

            hour, kwh = entry

            # Validate hour
            if not isinstance(hour, int) or not 0 <= hour <= 23:
                continue

            # Skip negative consumption values
            if not isinstance(kwh, (int, float)) or kwh < 0:
                continue

            self.all_readings.append((hour, kwh))


# 3. MEMORY-EFFICIENT GENERATOR
def spike_stream(readings, threshold):
    """
    Yields readings whose kWh strictly exceeds threshold.
    """

    for hour, kwh in readings:
        if kwh > threshold:
            yield (hour, kwh)


# 4. CAMPUS AUDIT REPORT
class CampusAuditReport(EnergySensor):

    def __init__(self, block_name, threshold_kwh, tariff_rate=8.5):

        # Initialize parent class
        super().__init__(block_name, threshold_kwh)

        self.tariff_rate = tariff_rate

    @audit_logger
    def generate_summary(self):
        """
        Generate an energy audit summary.
        """

        # Calculate total energy consumption
        total_kwh = sum(
            kwh for hour, kwh in self.all_readings
        )

        # Calculate estimated electricity cost
        total_cost = total_kwh * self.tariff_rate

        # Calculate spike events using generator
        spikes = list(
            spike_stream(self.all_readings, self.threshold_kwh)
        )

        spike_count = len(spikes)

        # Find peak consumption
        peak_kwh = max(
            (kwh for hour, kwh in spikes),
            default=0
        )

        # Calculate mean hourly consumption
        hourly_values = [
            kwh for hour, kwh in self.all_readings
        ]

        mean_consumption = (
            statistics.mean(hourly_values)
            if hourly_values else 0
        )

        # Return structured audit report
        return {
            "block_name": self.block_name,
            "total_kwh": total_kwh,
            "total_cost": total_cost,
            "spike_count": spike_count,
            "peak_kwh": peak_kwh,
            "mean_consumption": mean_consumption
        }


# 5. TEST HARNESS
if __name__ == "__main__":

    cs_block = CampusAuditReport(
        "Computer Science Block",
        threshold_kwh=50.0,
        tariff_rate=9.0
    )

    admin_block = CampusAuditReport(
        "Admin Block",
        threshold_kwh=30.0
    )

    cs_data = [
        (0, 42.5),
        (1, -15.0),
        (2, 55.0),
        (25, 60.0),
        (3, 50.0),
        (4, 72.0)
    ]

    admin_data = [
        (0, 20.0),
        (1, 35.0)
    ]

    cs_block.ingest_data(cs_data)
    admin_block.ingest_data(admin_data)

    # Verify instance isolation
    assert len(cs_block.all_readings) == 4
    assert len(admin_block.all_readings) == 2

    # Verify generator
    stream = spike_stream(
        cs_block.all_readings,
        cs_block.threshold_kwh
    )

    assert hasattr(stream, '__next__')

    assert list(stream) == [
        (2, 55.0),
        (4, 72.0)
    ]

    # Verify decorator metadata
    assert (
        cs_block.generate_summary.__name__
        == "generate_summary"
    )

    # Verify summary
    report = cs_block.generate_summary()

    assert isinstance(report, dict)
    assert report.get("total_kwh") == 219.5

    print("All assertions passed! Report:", report)

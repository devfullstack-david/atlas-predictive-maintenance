# Atlas Steelworks

![Atlas Steelworks logo](assets/atlas-steelworks-logo.png)

## Company overview

Atlas Steelworks is a fictional small metalworking company specializing in CNC machining. It manufactures machined metal components. Specific product lines have not yet been defined. The company operates ten CNC machining centers.

## Machine fleet

| Machine model | Description | Quantity |
| --- | --- | ---: |
| Atlas CM-400 | Compact machining center | 4 |
| Atlas CM-600 | Mid-range machining center | 3 |
| Atlas CM-800 HD | Heavy-duty machining center for larger workpieces | 3 |
| **Total** | | **10** |

Each machine will have a unique serial number and a model identifier. All model names and characteristics are fictional.

### Atlas CM-400

![Fictional Atlas CM-400 machine, key components, and sensor locations](assets/machines/atlas-cm-400-sensor-layout.png)

### Atlas CM-600

![Fictional Atlas CM-600 machine, key components, and sensor locations](assets/machines/atlas-cm-600-sensor-layout.png)

### Atlas CM-800 HD

![Fictional Atlas CM-800 HD machine, key components, and sensor locations](assets/machines/atlas-cm-800-hd-sensor-layout.png)

*The three machine illustrations are conceptual and show example component and sensor placement rather than actual engineering drawings.*

## Failure categories

- Spindle failures
- Tool wear or breakage
- Coolant system failures
- Motor and motion-axis failures
- Lubrication system failures

All three models may experience these failures, but their failure probabilities and deterioration patterns may differ. Model-specific rates are not yet defined.

## Operational measurements

- Vibration
- Temperature
- Operating hours
- Motor load
- Coolant pressure

Measurement units, sampling intervals and value ranges will be defined during dataset design.

## Dataset context

The synthetic dataset will include machine identification, timestamped failure and maintenance history, and operational measurements. It will support classification of failure occurrence and type, regression to estimate time until failure, and analysis of recurring failures by machine and model.

The company, equipment and generated observations are fictional and must not be presented as real industrial evidence.

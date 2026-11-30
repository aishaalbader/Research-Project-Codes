# ============================================================
# savings_calculator.py
# PDRC ENERGY AND FINANCIAL SAVINGS CALCULATOR
# ============================================================


# ============================================================
# 1. INPUT VALIDATION
# ============================================================

def validate_positive(value, name):
    """
    Make sure a value is positive.
    """

    if value <= 0:
        raise ValueError(
            f"{name} must be greater than zero."
        )


def validate_non_negative(value, name):
    """
    Make sure a value is zero or positive.
    """

    if value < 0:
        raise ValueError(
            f"{name} cannot be negative."
        )


# ============================================================
# 2. HVAC EFFICIENCY CONVERSION
# ============================================================

def seer_to_cop(seer):
    """
    Convert SEER approximately to COP.

    COP ≈ SEER / 3.412

    This is used only when COP is not directly available.
    """

    validate_positive(seer, "SEER")

    return seer / 3.412


# ============================================================
# 3. SAUDI ELECTRICITY TARIFF - 2027
# ============================================================

def get_saudi_tariff_2027(
    building_type,
    monthly_consumption_kwh=None
):
    """
    Return an approximate Saudi electricity consumption tariff
    for calculations starting in 2027.

    Returned value:
        SAR per kWh

    Fixed monthly breaker charges are not included because
    PDRC energy savings do not normally change breaker capacity.
    """

    building_type = building_type.lower().strip()

    if building_type == "residential":

        if monthly_consumption_kwh is None:
            raise ValueError(
                "Monthly consumption is required "
                "for residential tariff selection."
            )

        if monthly_consumption_kwh <= 6000:
            return 0.21

        return 0.33


    elif building_type == "commercial":

        if monthly_consumption_kwh is None:
            raise ValueError(
                "Monthly consumption is required "
                "for commercial tariff selection."
            )

        if monthly_consumption_kwh <= 6000:
            return 0.25

        return 0.35


    elif building_type == "industrial":

        return 0.23


    else:
        raise ValueError(
            "Unsupported building type. "
            "Use Residential, Commercial, or Industrial."
        )


# ============================================================
# 4. REDUCED ROOF HEAT GAIN
# ============================================================

def calculate_saved_heat_rate(
    roof_area_m2,
    roof_temperature_reduction_c,
    roof_u_value_w_m2k
):
    """
    Calculate the reduction in heat transfer through the roof.

    Formula:
        Q_saved = U * A * DeltaT

    Returns:
        Saved heat-transfer rate in watts (W)
    """

    validate_positive(
        roof_area_m2,
        "Roof area"
    )

    validate_non_negative(
        roof_temperature_reduction_c,
        "Roof temperature reduction"
    )

    validate_positive(
        roof_u_value_w_m2k,
        "Roof U-value"
    )

    saved_heat_rate_w = (
        roof_u_value_w_m2k
        * roof_area_m2
        * roof_temperature_reduction_c
    )

    return saved_heat_rate_w


# ============================================================
# 5. ANNUAL THERMAL ENERGY SAVINGS
# ============================================================

def calculate_annual_thermal_savings(
    saved_heat_rate_w,
    cooling_hours_per_day,
    cooling_days_per_year
):
    """
    Convert the reduced roof heat-transfer rate
    into annual thermal-energy savings.

    Returns:
        kWh thermal per year
    """

    validate_non_negative(
        saved_heat_rate_w,
        "Saved heat-transfer rate"
    )

    validate_positive(
        cooling_hours_per_day,
        "Cooling hours per day"
    )

    validate_positive(
        cooling_days_per_year,
        "Cooling days per year"
    )

    annual_cooling_hours = (
        cooling_hours_per_day
        * cooling_days_per_year
    )

    thermal_saving_kwh = (
        saved_heat_rate_w
        * annual_cooling_hours
        / 1000
    )

    return thermal_saving_kwh


# ============================================================
# 6. ELECTRICITY SAVINGS
# ============================================================

def calculate_electricity_savings(
    thermal_saving_kwh,
    cop
):
    """
    Convert thermal-energy savings into electrical-energy savings.

    Formula:
        Electricity Saved = Thermal Saving / COP

    Returns:
        kWh electricity saved per year
    """

    validate_non_negative(
        thermal_saving_kwh,
        "Thermal-energy saving"
    )

    validate_positive(
        cop,
        "HVAC COP"
    )

    electricity_saved_kwh = (
        thermal_saving_kwh / cop
    )

    return electricity_saved_kwh


# ============================================================
# 7. FINANCIAL SAVINGS
# ============================================================

def calculate_financial_savings(
    electricity_saved_kwh,
    electricity_tariff_sar_per_kwh
):
    """
    Calculate annual electricity-cost savings.

    Returns:
        SAR saved per year
    """

    validate_non_negative(
        electricity_saved_kwh,
        "Electricity saving"
    )

    validate_non_negative(
        electricity_tariff_sar_per_kwh,
        "Electricity tariff"
    )

    annual_saving_sar = (
        electricity_saved_kwh
        * electricity_tariff_sar_per_kwh
    )

    return annual_saving_sar


# ============================================================
# 8. COATING COST
# ============================================================

def calculate_coating_cost(
    roof_area_m2,
    coating_cost_sar_per_m2
):
    """
    Calculate the estimated total PDRC coating cost.

    The price per square metre should normally come
    from materials.py.
    """

    validate_positive(
        roof_area_m2,
        "Roof area"
    )

    validate_non_negative(
        coating_cost_sar_per_m2,
        "Coating cost per m2"
    )

    total_cost_sar = (
        roof_area_m2
        * coating_cost_sar_per_m2
    )

    return total_cost_sar


# ============================================================
# 9. PAYBACK PERIOD
# ============================================================

def calculate_payback_period(
    total_coating_cost_sar,
    annual_saving_sar
):
    """
    Calculate the simple payback period.

    Formula:
        Payback = Initial Cost / Annual Savings

    Returns:
        Payback period in years
    """

    validate_non_negative(
        total_coating_cost_sar,
        "Total coating cost"
    )

    if annual_saving_sar <= 0:
        return None

    return (
        total_coating_cost_sar
        / annual_saving_sar
    )


# ============================================================
# 10. COMPLETE SAVINGS CALCULATION
# ============================================================

def calculate_savings(
    city,
    roof_area_m2,
    roof_temperature_reduction_c,
    roof_u_value_w_m2k,
    cooling_hours_per_day,
    cooling_days_per_year,
    cop,
    electricity_tariff_sar_per_kwh,
    coating_cost_sar_per_m2,
    material_name="PDRC Material"
):
    """
    Run the complete thermal, energy, and financial calculation.

    roof_temperature_reduction_c should ideally represent:

        Conventional roof temperature
        minus
        PDRC roof temperature

    rather than only the sub-ambient temperature difference.
    """

    # Reduced roof heat-transfer rate
    saved_heat_rate_w = (
        calculate_saved_heat_rate(
            roof_area_m2,
            roof_temperature_reduction_c,
            roof_u_value_w_m2k
        )
    )


    # Annual thermal-energy saving
    thermal_energy_saved_kwh = (
        calculate_annual_thermal_savings(
            saved_heat_rate_w,
            cooling_hours_per_day,
            cooling_days_per_year
        )
    )


    # Electrical-energy saving
    electricity_saved_kwh = (
        calculate_electricity_savings(
            thermal_energy_saved_kwh,
            cop
        )
    )


    # Annual financial saving
    annual_saving_sar = (
        calculate_financial_savings(
            electricity_saved_kwh,
            electricity_tariff_sar_per_kwh
        )
    )


    # PDRC coating cost
    coating_cost_sar = (
        calculate_coating_cost(
            roof_area_m2,
            coating_cost_sar_per_m2
        )
    )


    # Simple payback period
    payback_years = (
        calculate_payback_period(
            coating_cost_sar,
            annual_saving_sar
        )
    )


    # Return all results in one dictionary
    return {

        "city":
            city,

        "material":
            material_name,

        "roof_area_m2":
            round(roof_area_m2, 2),

        "roof_temperature_reduction_c":
            round(
                roof_temperature_reduction_c,
                2
            ),

        "saved_heat_rate_w":
            round(saved_heat_rate_w, 2),

        "thermal_energy_saved_kwh_year":
            round(
                thermal_energy_saved_kwh,
                2
            ),

        "electricity_saved_kwh_year":
            round(
                electricity_saved_kwh,
                2
            ),

        "annual_saving_sar":
            round(
                annual_saving_sar,
                2
            ),

        "coating_cost_sar":
            round(
                coating_cost_sar,
                2
            ),

        "payback_years":
            (
                round(payback_years, 2)
                if payback_years is not None
                else None
            )
    }


# ============================================================
# 11. DISPLAY RESULT
# ============================================================

def display_savings_report(results):
    """
    Display the calculation results in a clear format.
    """

    print("\n")
    print("=" * 60)

    print(
        "PDRC ENERGY AND FINANCIAL SAVINGS REPORT"
    )

    print("=" * 60)

    print(
        f"City: {results['city']}"
    )

    print(
        f"Material: {results['material']}"
    )

    print(
        f"Roof Area: "
        f"{results['roof_area_m2']:.2f} m2"
    )

    print(
        f"Roof Temperature Reduction: "
        f"{results['roof_temperature_reduction_c']:.2f} °C"
    )

    print("-" * 60)

    print(
        f"Electricity Saved: "
        f"{results['electricity_saved_kwh_year']:,.2f} "
        f"kWh/year"
    )

    print(
        f"Annual Financial Saving: "
        f"{results['annual_saving_sar']:,.2f} SAR/year"
    )

    print(
        f"Estimated Coating Cost: "
        f"{results['coating_cost_sar']:,.2f} SAR"
    )

    if results["payback_years"] is None:

        print(
            "Payback Period: Not available"
        )

    else:

        print(
            f"Payback Period: "
            f"{results['payback_years']:.2f} years"
        )

    print("=" * 60)

    print(
        "Note: Results are engineering estimates "
        "and not guaranteed field performance."
    )


# ============================================================
# 12. EXAMPLE PRELIMINARY RUN
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # Example values only.
    #
    # Final values should later come from:
    #
    # thermal_engine.py -> roof temperature reduction
    # materials.py      -> coating cost
    # GUI               -> roof area / building information
    # --------------------------------------------------------

    example_results = calculate_savings(

        city="Riyadh",

        roof_area_m2=100,

        roof_temperature_reduction_c=6.0,

        roof_u_value_w_m2k=0.50,

        cooling_hours_per_day=10,

        cooling_days_per_year=300,

        cop=3.5,

        electricity_tariff_sar_per_kwh=0.21,

        coating_cost_sar_per_m2=400,

        material_name="SiO2/HfO2/Ag Multilayer"
    )


    display_savings_report(
        example_results
    )

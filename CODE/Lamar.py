# ============================================================
# savings_calculator.py
# PDRC ENERGY AND FINANCIAL SAVINGS CALCULATOR
# ============================================================


# ============================================================
# 1. INPUT VALIDATION
# ============================================================

def validate_positive(
    value,
    name
):
    """
    Ensure that a value is greater than zero.
    """

    if value <= 0:

        raise ValueError(
            f"{name} must be greater than zero."
        )


def validate_non_negative(
    value,
    name
):
    """
    Ensure that a value is zero or positive.
    """

    if value < 0:

        raise ValueError(
            f"{name} cannot be negative."
        )


# ============================================================
# 2. SEER TO COP CONVERSION
# ============================================================

def seer_to_cop(
    seer
):
    """
    Approximate conversion from SEER to COP.

    COP ≈ SEER / 3.412

    Direct COP values should be used when available.
    """

    validate_positive(
        seer,
        "SEER"
    )

    return (
        seer / 3.412
    )


# ============================================================
# 3. REDUCED ROOF HEAT GAIN
# ============================================================

def calculate_saved_heat_rate(

    roof_area_m2,

    roof_surface_temperature_reduction_c,

    roof_u_value_w_m2k
):
    """
    Estimate the reduction in heat transfer
    through the building roof.

    Formula:

        Q_saved = U * A * Delta_T_roof

    IMPORTANT:

        Delta_T_roof must represent:

        Conventional roof surface temperature
        minus
        PDRC roof surface temperature

    It is NOT automatically equal to the
    sub-ambient Delta T calculated by thermal_engine.py.

    Returns:
        Reduced heat-transfer rate in watts (W).
    """

    validate_positive(
        roof_area_m2,
        "Roof area"
    )


    validate_non_negative(
        roof_surface_temperature_reduction_c,
        "Roof surface temperature reduction"
    )


    validate_positive(
        roof_u_value_w_m2k,
        "Roof U-value"
    )


    saved_heat_rate_w = (

        roof_u_value_w_m2k

        * roof_area_m2

        * roof_surface_temperature_reduction_c
    )


    return (
        saved_heat_rate_w
    )


# ============================================================
# 4. ANNUAL THERMAL ENERGY SAVINGS
# ============================================================

def calculate_annual_thermal_savings(

    saved_heat_rate_w,

    equivalent_cooling_hours_per_day,

    cooling_days_per_year
):
    """
    Convert reduced roof heat gain into
    annual thermal-energy savings.

    Returns:
        kWh thermal per year.
    """

    validate_non_negative(
        saved_heat_rate_w,
        "Saved heat-transfer rate"
    )


    validate_positive(
        equivalent_cooling_hours_per_day,
        "Equivalent cooling hours per day"
    )


    validate_positive(
        cooling_days_per_year,
        "Cooling days per year"
    )


    if (
        equivalent_cooling_hours_per_day
        > 24
    ):

        raise ValueError(
            "Cooling hours per day "
            "cannot exceed 24."
        )


    if (
        cooling_days_per_year
        > 366
    ):

        raise ValueError(
            "Cooling days per year "
            "cannot exceed 366."
        )


    annual_cooling_hours = (

        equivalent_cooling_hours_per_day

        * cooling_days_per_year
    )


    thermal_saving_kwh = (

        saved_heat_rate_w

        * annual_cooling_hours

        / 1000
    )


    return (
        thermal_saving_kwh
    )


# ============================================================
# 5. ELECTRICAL ENERGY SAVINGS
# ============================================================

def calculate_electricity_savings(

    thermal_saving_kwh,

    hvac_cop
):
    """
    Convert thermal-energy savings into
    electrical-energy savings.

    Formula:

        Electrical Saving
        =
        Thermal Saving / COP

    Returns:
        kWh electricity saved per year.
    """

    validate_non_negative(
        thermal_saving_kwh,
        "Thermal-energy saving"
    )


    validate_positive(
        hvac_cop,
        "HVAC COP"
    )


    electricity_saved_kwh = (

        thermal_saving_kwh

        / hvac_cop
    )


    return (
        electricity_saved_kwh
    )


# ============================================================
# 6. FINANCIAL SAVINGS
# ============================================================

def calculate_financial_savings(

    electricity_saved_kwh,

    electricity_tariff_sar_per_kwh
):
    """
    Calculate annual electricity-cost savings.

    Formula:

        SAR saved/year
        =
        kWh saved/year
        ×
        electricity tariff

    Returns:
        SAR per year.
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


    return (
        annual_saving_sar
    )


# ============================================================
# 7. PDRC COATING COST
# ============================================================

def calculate_coating_cost(

    roof_area_m2,

    coating_cost_sar_per_m2
):
    """
    Calculate total PDRC coating cost.

    During final integration,
    coating_cost_sar_per_m2 should come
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


    return (
        total_cost_sar
    )


# ============================================================
# 8. SIMPLE PAYBACK PERIOD
# ============================================================

def calculate_payback_period(

    total_coating_cost_sar,

    annual_saving_sar
):
    """
    Calculate simple payback period.

    Formula:

        Payback
        =
        Initial PDRC cost
        /
        Annual financial saving

    Returns:
        Years.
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
# 9. COMPLETE SAVINGS CALCULATION
# ============================================================

def calculate_savings(

    city,

    roof_area_m2,

    roof_surface_temperature_reduction_c,

    roof_u_value_w_m2k,

    equivalent_cooling_hours_per_day,

    cooling_days_per_year,

    hvac_cop,

    electricity_tariff_sar_per_kwh,

    coating_cost_sar_per_m2,

    material_name="PDRC Material"
):
    """
    Run the complete energy and financial
    savings calculation.

    IMPORTANT:

    roof_surface_temperature_reduction_c
    represents:

        T_conventional_roof
        -
        T_PDRC_roof

    This is different from:

        T_ambient
        -
        T_PDRC_roof

    used as sub-ambient Delta T
    in thermal_engine.py.
    """


    # --------------------------------------------------------
    # Reduced roof heat transfer
    # --------------------------------------------------------

    saved_heat_rate_w = (

        calculate_saved_heat_rate(

            roof_area_m2,

            roof_surface_temperature_reduction_c,

            roof_u_value_w_m2k
        )
    )


    # --------------------------------------------------------
    # Annual thermal-energy saving
    # --------------------------------------------------------

    thermal_energy_saved_kwh = (

        calculate_annual_thermal_savings(

            saved_heat_rate_w,

            equivalent_cooling_hours_per_day,

            cooling_days_per_year
        )
    )


    # --------------------------------------------------------
    # Electrical-energy saving
    # --------------------------------------------------------

    electricity_saved_kwh = (

        calculate_electricity_savings(

            thermal_energy_saved_kwh,

            hvac_cop
        )
    )


    # --------------------------------------------------------
    # Annual financial saving
    # --------------------------------------------------------

    annual_saving_sar = (

        calculate_financial_savings(

            electricity_saved_kwh,

            electricity_tariff_sar_per_kwh
        )
    )


    # --------------------------------------------------------
    # Initial coating cost
    # --------------------------------------------------------

    coating_cost_sar = (

        calculate_coating_cost(

            roof_area_m2,

            coating_cost_sar_per_m2
        )
    )


    # --------------------------------------------------------
    # Simple payback
    # --------------------------------------------------------

    payback_years = (

        calculate_payback_period(

            coating_cost_sar,

            annual_saving_sar
        )
    )


    # --------------------------------------------------------
    # Output dictionary
    # --------------------------------------------------------

    return {

        "city":
            city,

        "material":
            material_name,

        "roof_area_m2":
            round(
                roof_area_m2,
                2
            ),

        "roof_surface_temperature_reduction_c":
            round(
                roof_surface_temperature_reduction_c,
                2
            ),

        "saved_heat_rate_w":
            round(
                saved_heat_rate_w,
                2
            ),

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
                round(
                    payback_years,
                    2
                )

                if payback_years
                is not None

                else None
            )
    }


# ============================================================
# 10. DISPLAY TABLE 2
# ============================================================

def display_savings_report(
    results
):
    """
    Display the main outputs required
    for Table 2 in the report.
    """

    print("\n")

    print(
        "=" * 68
    )

    print(
        "PDRC ENERGY AND FINANCIAL SAVINGS - TABLE 2"
    )

    print(
        "=" * 68
    )


    print(
        f"City: "
        f"{results['city']}"
    )


    print(
        f"Material: "
        f"{results['material']}"
    )


    print(
        f"Roof Area: "
        f"{results['roof_area_m2']:.2f} m2"
    )


    print(
        f"Roof Surface Temperature Reduction: "
        f"{results['roof_surface_temperature_reduction_c']:.2f} °C"
    )


    print(
        "-" * 68
    )


    print(
        f"Electricity Saved: "
        f"{results['electricity_saved_kwh_year']:,.2f} "
        f"kWh/year"
    )


    print(
        f"Annual Financial Saving: "
        f"{results['annual_saving_sar']:,.2f} "
        f"SAR/year"
    )


    print(
        f"Estimated Coating Cost: "
        f"{results['coating_cost_sar']:,.2f} "
        f"SAR"
    )


    if (
        results["payback_years"]
        is None
    ):

        print(
            "Payback Period: "
            "Not available"
        )

    else:

        print(
            f"Payback Period: "
            f"{results['payback_years']:.2f} "
            f"years"
        )


    print(
        "=" * 68
    )


    print(
        "Note: Results are engineering estimates "
        "and not guaranteed field performance."
    )


# ============================================================
# 11. PRELIMINARY EXAMPLE
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # IMPORTANT:
    #
    # The following values are preliminary examples.
    #
    # They must NOT be treated as final project results
    # until the required physical and economic assumptions
    # are validated.
    #
    # The coating cost of 400 SAR/m2 corresponds to the
    # current central preliminary benchmark in materials.py.
    # --------------------------------------------------------

    example_results = (

        calculate_savings(

            city="Riyadh",

            roof_area_m2=100,

            roof_surface_temperature_reduction_c=6.0,

            roof_u_value_w_m2k=0.50,

            equivalent_cooling_hours_per_day=10,

            cooling_days_per_year=300,

            hvac_cop=3.5,

            electricity_tariff_sar_per_kwh=0.21,

            coating_cost_sar_per_m2=400,

            material_name=(
                "SiO2/HfO2/Ag Multilayer"
            )
        )
    )


    display_savings_report(
        example_results
    )

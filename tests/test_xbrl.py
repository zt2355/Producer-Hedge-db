from cqlhedge.xbrl import hedge_facts, parse_instance

INSTANCE = b"""<?xml version="1.0" encoding="utf-8"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"
    xmlns:xbrldi="http://xbrl.org/2006/xbrldi"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xmlns:us-gaap="http://fasb.org/us-gaap/2025"
    xmlns:dvn="http://www.devonenergy.com/20260630"
    xmlns:iso4217="http://www.xbrl.org/2003/iso4217"
    xmlns:utr="http://www.xbrl.org/2009/utr">
  <xbrli:context id="c1">
    <xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">0001090012</xbrli:identifier>
      <xbrli:segment>
        <xbrldi:explicitMember dimension="us-gaap:DerivativeInstrumentRiskAxis">dvn:WTIBrentQ3-Q42026Member</xbrldi:explicitMember>
      </xbrli:segment></xbrli:entity>
    <xbrli:period><xbrli:startDate>2026-01-01</xbrli:startDate><xbrli:endDate>2026-06-30</xbrli:endDate></xbrli:period>
  </xbrli:context>
  <xbrli:context id="c2">
    <xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">0001090012</xbrli:identifier></xbrli:entity>
    <xbrli:period><xbrli:instant>2026-06-30</xbrli:instant></xbrli:period>
  </xbrli:context>
  <xbrli:unit id="bbl"><xbrli:measure>utr:bbl</xbrli:measure></xbrli:unit>
  <xbrli:unit id="usdbbl"><xbrli:divide>
    <xbrli:unitNumerator><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unitNumerator>
    <xbrli:unitDenominator><xbrli:measure>utr:bbl</xbrli:measure></xbrli:unitDenominator>
  </xbrli:divide></xbrli:unit>
  <us-gaap:DerivativeNonmonetaryNotionalAmountVolume contextRef="c1" unitRef="bbl" decimals="INF">8000</us-gaap:DerivativeNonmonetaryNotionalAmountVolume>
  <dvn:WeightedAverageDifferentialToWTI contextRef="c1" unitRef="usdbbl" decimals="2">-5.66</dvn:WeightedAverageDifferentialToWTI>
  <us-gaap:DerivativeSwapTypeAverageFixedPrice contextRef="c1" unitRef="usdbbl" xsi:nil="true"/>
  <us-gaap:Cash contextRef="c2" unitRef="usdbbl">1</us-gaap:Cash>
</xbrli:xbrl>"""


def test_parse_instance_fields():
    facts = {f.concept: f for f in parse_instance(INSTANCE)}
    vol = facts["us-gaap:DerivativeNonmonetaryNotionalAmountVolume"]
    assert vol.value == 8000 and vol.unit == "utr:bbl"
    assert (vol.period_start, vol.period_end) == ("2026-01-01", "2026-06-30")
    assert vol.dims == (("us-gaap:DerivativeInstrumentRiskAxis", "dvn:WTIBrentQ3-Q42026Member"),)
    diff = facts["dvn:WeightedAverageDifferentialToWTI"]
    assert diff.value == -5.66 and diff.unit == "iso4217:USD/utr:bbl"
    assert facts["us-gaap:DerivativeSwapTypeAverageFixedPrice"].value is None
    assert facts["us-gaap:Cash"].period_start is None and facts["us-gaap:Cash"].dims == ()


def test_hedge_facts_needs_dims_and_concept():
    names = {f.concept for f in hedge_facts(parse_instance(INSTANCE))}
    assert names == {"us-gaap:DerivativeNonmonetaryNotionalAmountVolume",
                     "dvn:WeightedAverageDifferentialToWTI",
                     "us-gaap:DerivativeSwapTypeAverageFixedPrice"}

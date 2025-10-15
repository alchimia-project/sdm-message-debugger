/*
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto

Unit tests written for metadata_browser. It seemed there is no easy out-of-the-box
solution for VSCode without NodeJS.

Open index.html in browser to run.
*/


// Custom assertion function for unit testing
function myAssertEquals(expected, actual)
{
    if (actual !== expected)
    {
        console.error(`❌ expected ${expected}, got ${actual}`);
    }
    else
    {
        console.log(`✅ assertion OK (${expected})`);
    }
}


(function test_getIsoDateTimeDiffAsString()
{
    const baseDateTime = "2025-08-01T12:00:00Z";
    
    // Zero difference
    myAssertEquals("+0.000s", getIsoDateTimeDiffAsString(baseDateTime, baseDateTime));
    
    // Fractions of second only
    myAssertEquals("+0.456s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:00:00.4567Z"));
    myAssertEquals("+0.300s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:00:00.3Z"));
    myAssertEquals("+0.020s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:00:00.020Z"));
    myAssertEquals("+0.001s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:00:00.001Z"));

    // Seconds only without fractions
    myAssertEquals("+6.000s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:00:06Z"));

    // Minutes only
    myAssertEquals("+13m 0.000s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:13:00Z"));

    // Minutes and seconds
    myAssertEquals("+7m 8.230s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T12:07:08.23Z"));

    // Hours only
    myAssertEquals("+5h 0m 0.000s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T17:00:00Z"));

    // Hours and below
    myAssertEquals("+2h 3m 4.500s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-01T14:03:04.5Z"));

    // Days only
    myAssertEquals("+1d 0h 0m 0.000s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-02T12:00:00Z"));

    // Days and minutes only
    myAssertEquals("+1d 0h 1m 0.000s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-02T12:01:00Z"));

    // All components available, lowest possible value
    myAssertEquals("+1d 1h 1m 1.170s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-02T13:01:01.17Z"));

    // All components available, higher possible values
    myAssertEquals("+25d 23h 59m 59.900s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-27T11:59:59.9Z"));

    // Time zone testing
    myAssertEquals("+25d 23h 59m 59.900s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-27T11:59:59.9+00:00"));
    myAssertEquals("+25d 23h 59m 59.900s", getIsoDateTimeDiffAsString(baseDateTime, "2025-08-27T13:59:59.9+02:00"));
})();

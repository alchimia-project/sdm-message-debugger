/*
File creator: Petri Kannisto, BFI (VDEh-Betriebsforschungsinstitut)
File created: August 2025
Editor(s): Petri Kannisto

Functions specific to the metadata browser page
*/

const ELEM_ID_SELECT_TABLE = "select-table";
const ELEM_ID_ERROR_MESSAGE_SPECIFIC = "error-msg-specific";
const ELEM_ID_ALL_CONTROLS_CONTAINER = "all-controls-container";
const ELEM_ID_UPDATING_MESSAGE = "updating-msg";
const ELEM_ID_CONTAINER_DATA_SELECTION = "container-data-selection";
const ELEM_ID_SELECT_PROCESSNAME = "select-processname";
const ELEM_ID_CONTAINER_PROCESSNAME = "container-processname";
const ELEM_ID_SELECT_HEATNUMBER = "select-heatnumber";
const ELEM_ID_CONTAINER_HEATNUMBER = "container-heatnumber";
const ELEM_ID_BUTTON_SHOWLATEST = "button-showlatest";
const ELEM_ID_CONTAINER_SHOWLATEST = "container-showlatest";
const ELEM_ID_CONTAINER_TIME_OPTIONS = "container-time-options";
const ELEM_ID_SELECT_TIMEFIELD = "select-timefield";
const ELEM_ID_SELECT_TIMEDISPLAY = "select-timedisplay";

// Element IDs for message type information
const ELEM_ID_MESSAGE_DATA_RETRIEVED = "msg-data-retrieved";
const ELEM_ID_MESSAGE_TOTAL_COUNT = "msg-total-count";
const ELEM_ID_MESSAGE_OVERVIEW = "msg-overview";
const ELEM_ID_MESSAGE_OLDEST_TYPE = "msg-oldest-type";
const ELEM_ID_MESSAGE_OLDEST_TIME = "msg-oldest-time";
const ELEM_ID_MESSAGE_NEWEST_TYPE = "msg-newest-type";
const ELEM_ID_MESSAGE_NEWEST_TIME = "msg-newest-time";
const ELEM_ID_MESSAGE_INFO_ALL_TYPES = "msg-info-all-types";


// Set up JavaScript logic for the page
async function metadataBrowserPageLoad()
{
    // Hide any elements hidden by default.
    // Not hiding anything in CSS so that all visibility changes would happen in one location.
    showMessageOrHideElement(ELEM_ID_ERROR_MESSAGE_SPECIFIC, "");
    setElementVisibility(ELEM_ID_CONTAINER_DATA_SELECTION, false);

    // No process selected by default:
    clearAndActivateAfterProcessSelection(false);

    // Setting up event handlers

    let selectDatabaseDropdown = document.getElementById(ELEM_ID_SELECT_TABLE);
    selectDatabaseDropdown.onchange = handleOnChange_databaseDropdown;

    let processDropdown = document.getElementById(ELEM_ID_SELECT_PROCESSNAME);
    processDropdown.onchange = handleOnChange_processDropdown;

    let heatDropdown = document.getElementById(ELEM_ID_SELECT_HEATNUMBER);
    heatDropdown.onchange = handleOnChange_heatDropdown;

    let showLatestDataButton = document.getElementById(ELEM_ID_BUTTON_SHOWLATEST);
    showLatestDataButton.onclick = handleButtonPressed_showLatestData;

    // Populating database references
    await doActionInUi(
        async function() {
            await doHttpGetOnMetadata(`/tables`, resultHandler_tables);
        }
    );
}


async function handleOnChange_databaseDropdown()
{
    await doActionInUi(
        async function() {
            
            // Clear any process- and heat-dependent data
            clearAndActivateAfterProcessSelection(false);

            // Populate process names dropdown
            const database = document.getElementById(ELEM_ID_SELECT_TABLE).value;
            await doHttpGetOnMetadata(`/process_names/${database}`, resultHandler_processNames);
        }
    );
}


async function handleOnChange_processDropdown()
{
    await doActionInUi(
        async function()
        {
            clearAndActivateAfterProcessSelection(false);

            // Populate heat numbers dropdown
            const database = document.getElementById(ELEM_ID_SELECT_TABLE).value;
            const process = document.getElementById(ELEM_ID_SELECT_PROCESSNAME).value;
            await doHttpGetOnMetadata(`/heat_numbers/${database}/${process}`, resultHandler_heatNumbers);
        }
    );
}


async function handleOnChange_heatDropdown()
{
    clearAndActivateAfterHeatSelection(true);
    showHeatData();
}

 
async function handleButtonPressed_showLatestData()
{
    showHeatData();
}


// Populate tables into dropdown
function resultHandler_tables(jsonFromApi)
{
    populateDropdownFromArray(ELEM_ID_SELECT_TABLE, jsonFromApi);
}


// Populate process names into dropdown
function resultHandler_processNames(jsonFromApi)
{
    populateDropdownFromArray(ELEM_ID_SELECT_PROCESSNAME, jsonFromApi);

    // Show data selection container
    setElementVisibility(ELEM_ID_CONTAINER_DATA_SELECTION, true);
}


// Populate heat numbers into dropdown
function resultHandler_heatNumbers(jsonFromApi)
{
    populateDropdownFromArray(ELEM_ID_SELECT_HEATNUMBER, jsonFromApi);

    // Showing heat selection
    setElementVisibility(ELEM_ID_CONTAINER_HEATNUMBER, true);

    clearAndActivateAfterProcessSelection(true);

    // Show data selection container
    setElementVisibility(ELEM_ID_CONTAINER_DATA_SELECTION, true);
}


// Reusable function to show heat data
async function showHeatData()
{
    await doActionInUi(
        async function()
        {
            // Showing heat data
            const database = document.getElementById(ELEM_ID_SELECT_TABLE).value;
            const processName = document.getElementById(ELEM_ID_SELECT_PROCESSNAME).value;
            const heatNumber = document.getElementById(ELEM_ID_SELECT_HEATNUMBER).value;
            const timeField = document.getElementById(ELEM_ID_SELECT_TIMEFIELD).value;
            await doHttpGetOnMetadata(
                `/messages/${database}/${processName}/${heatNumber}?timefield=${timeField}`,
                resultHandler_heatMetadata
            );
        }
    );
}


// Function skeleton to disable/enable controls during actions and show errors if any.
async function doActionInUi(actionWorkerFcn)
{
    // Clear error if any
    showErrorMessage("");
    
    // Prevent controls from being used
    setUpdateModeForControls(true);
    
    try
    {
        await actionWorkerFcn();
    }
    catch (err)
    {
        showErrorMessage(err);
    }

    // Enable controls again
    setUpdateModeForControls(false);
}


// Reusable function to call HTTP get
async function doHttpGetOnMetadata(requestUrl, handleResultFcn)
{
    clearMessageInformation();
    
    // Perform HTTP request
    try
    {
        let fullRequestUrl = buildLocalUrl("/backend" + requestUrl);
        
        const response = await fetch(fullRequestUrl); // No explicit HTTP method given -> Will default to HTTP GET
        const jsonFromApi = await response.json();
        
        if (response.ok !== true)
        {
            handleErrorFromApi(response.status, response.statusText, jsonFromApi);
        }
        else
        {
            handleResultFcn(jsonFromApi);
        }
    }
    catch (err)
    {
        showErrorMessage(err);
    }
}


// Handler function for the HTTP results for heat metadata
function resultHandler_heatMetadata(jsonFromApi)
{
    // Check time formatting mode
    const isRelativeTimeFormatting = document.getElementById(ELEM_ID_SELECT_TIMEDISPLAY).value === "relative";
    
    // Retrieval timestamp
    showMessageOrHideElement(ELEM_ID_MESSAGE_DATA_RETRIEVED, "Data retrieved (local time): " + new Date().toLocaleString());

    let totalCount = 0;

    jsonFromApi["message_types"].forEach(item =>
    {
        totalCount += item["count"];
    });

    const oldestMessageTimeIso = jsonFromApi["oldest_message"]["time"];
    const newestMessageTimeFormatted = formatTimeValue(oldestMessageTimeIso, jsonFromApi["newest_message"]["time"], isRelativeTimeFormatting);

    // Oldest and newest message
    setElementDisplay(ELEM_ID_MESSAGE_OVERVIEW, true);
    assignTextToElement(ELEM_ID_MESSAGE_NEWEST_TYPE, jsonFromApi["newest_message"]["type"]);
    assignTextToElement(ELEM_ID_MESSAGE_OLDEST_TYPE, jsonFromApi["oldest_message"]["type"]);
    assignTextToElement(ELEM_ID_MESSAGE_NEWEST_TIME, newestMessageTimeFormatted);
    assignTextToElement(ELEM_ID_MESSAGE_OLDEST_TIME, oldestMessageTimeIso);
    
    // Message types
    const tableElement = buildTableFromMessageInfo(jsonFromApi, oldestMessageTimeIso, isRelativeTimeFormatting);
    const tableHolderElement = document.getElementById(ELEM_ID_MESSAGE_INFO_ALL_TYPES);
    tableHolderElement.appendChild(tableElement);

    // Show total count
    showMessageOrHideElement(ELEM_ID_MESSAGE_TOTAL_COUNT, "Total message count: " + totalCount);
}


// Builds the table for message information
function buildTableFromMessageInfo(jsonFromApi, oldestMessageTimeIso, isRelativeTimeFormatting)
{
    // TODO-later: this will not work if some timestamps are empty
    
    const cssClassTdNumeric = "numeric";
    const table = document.createElement("table");

    // Generate header
    const headerRow = document.createElement("tr");
    const headerTexts = ["Type", "Count", "Timestamps"];
    headerTexts.forEach(item => {
        addChildToParentElement(headerRow, "th", item);
    });

    table.appendChild(headerRow);

    // Add data
    jsonFromApi["message_types"].forEach(item =>
    {
        const row = document.createElement("tr");
        addChildToParentElement(row, "td", item["type"]);
        addChildToParentElement(row, "td", item["count"], cssClassTdNumeric);
        const timestampsValue = formatDatetimesToLines(item["times"], oldestMessageTimeIso, isRelativeTimeFormatting, cssClassTdNumeric);
        addChildToParentElement(row, "td", timestampsValue, cssClassTdNumeric);
        table.appendChild(row);
    });

    return table;
}


// Formats multiple datetimes, separated with newline
function formatDatetimesToLines(timestamps, oldestTimestamp, isRelativeTimeFormatting)
{
    let retval = "";
    
    for (let a = 0; a < timestamps.length; ++a)
    {
        const current = timestamps[a];

        // "..." indicates truncated values in this API
        if (current != "...")
        {
            retval = retval + formatTimeValue(oldestTimestamp, current, isRelativeTimeFormatting);
        }
        else
        {
            retval = retval + current;
        }
        
        // Omit newline after the last item
        if (a < timestamps.length - 1)
        {
            retval = retval + "<br />";
        }
    }

    return retval;
}


// Add a child to parent HTML element
function addChildToParentElement(parentElem, childElemName, childElemText, cssClass)
{
    const childElem = document.createElement(childElemName);

    if (cssClass)
    {
        childElem.classList.add(cssClass);
    }
    
    // Must use innerHTML as some content comes with HTML tags
    childElem.innerHTML = childElemText;
    parentElem.appendChild(childElem);
}


// Format time value after options
function formatTimeValue(baseLineIsoDate, dateToFormat, isRelativeMode)
{
    if (isRelativeMode)
    {
        return getIsoDateTimeDiffAsString(baseLineIsoDate, dateToFormat);
    }

    // Absolute display -> show as it is
    return dateToFormat;
}


// To be called when the user has either selected a process or
// made the process selection void.
function clearAndActivateAfterProcessSelection(isProcessSelected)
{
    // In any case, any heat selection is now void
    clearAndActivateAfterHeatSelection(false);

    // A heat can be selected if a process has been selected
    setElementVisibility(ELEM_ID_CONTAINER_HEATNUMBER, isProcessSelected);
}


// To be called when the user has either selected a heat or
// made the heat selection void.
function clearAndActivateAfterHeatSelection(isHeatSelected)
{
    // Hide or show "show latest" button
    setElementVisibility(ELEM_ID_CONTAINER_SHOWLATEST, isHeatSelected);

    // Clear/hide anything that has come from the message resource
    clearMessageInformation();
}


// Clear any message information retrieved earlier
function clearMessageInformation()
{
    // Hide overview information
    showMessageOrHideElement(ELEM_ID_MESSAGE_TOTAL_COUNT, "");
    setElementDisplay(ELEM_ID_MESSAGE_OVERVIEW, false);
    
    // Clear previous message information
    document.getElementById(ELEM_ID_MESSAGE_INFO_ALL_TYPES).innerHTML = "";

    // TODO-later Clear+hide warnings too
}


// Format the difference of two ISO dates in human-readable way
function getIsoDateTimeDiffAsString(isoDateStr1, isoDateStr2)
{
    // This function has unit test to be run in the web browser! See:
    // - test_getIsoDateTimeDiffAsString()
    // - /frontend/static/js_test/index.html
    
    // Get difference; this supports time zones!
    const isoDate1 = new Date(isoDateStr1);
    const isoDate2 = new Date(isoDateStr2);
    const diffMs = Math.abs(isoDate2 - isoDate1);

    // Get each time component for formatting
    const diffD = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    const diffH = Math.floor((diffMs / (1000 * 60 * 60)) % 24);
    const diffM = Math.floor((diffMs / (1000 * 60)) % 60);
    const diffS = Math.floor((diffMs / 1000) % 60);
    const diffFNum = Math.floor((diffMs) % 1000);
    // Add leading zeros to fractions if needed
    const diffF = diffFNum < 10 ? "00" + diffFNum : diffFNum < 100 ? "0" + diffFNum : diffFNum;

    let result = "";

    // Omit any leading zero components but always show seconds and zeros in between non-zero components
    if (diffD > 0)
    {
        result = result + `${diffD}d `;
    }
    if (diffH > 0 || result)
    {
        result = result + `${diffH}h `;
    }
    if (diffM > 0 || result)
    {
        result = result + `${diffM}m `;
    }

    return `+${result}${diffS}.${diffF}s`;
}


// Reusable method to handle HTTP API results
function handleErrorFromApi(statusCode, statusText, responseObject)
{
    let statusMessage = ""

    try
    {
        statusMessage = `${responseObject["message"]} (HTTP ${statusCode} ${statusText})`;
    }
    catch
    {
        statusMessage = `Failure (HTTP ${statusCode} ${statusText})`;
    }

    showErrorMessage(statusMessage);
}


// Enables or disables data selection controls. To be used while waiting for an action to finish.
function setUpdateModeForControls(isUpdating)
{
    // Certain element are hidden during updates
    setElementDisplay(ELEM_ID_ALL_CONTROLS_CONTAINER, isUpdating !== true);

    // Show or hide message about updating
    let updatingMessage = isUpdating ? "Updating page..." : "";
    showMessageOrHideElement(ELEM_ID_UPDATING_MESSAGE, updatingMessage);
}


// Tool function to set element visibility
function setElementVisibility(elementId, isVisible)
{
    const visibilityValue = isVisible === true ? "visible" : "hidden";
    let elementObject = document.getElementById(elementId);
    elementObject.style.visibility = visibilityValue;
}


// Populate a dropdown from an array.
// The items can be either strings or arrays of strings with two elements.
function populateDropdownFromArray(elementId, myArray)
{
    // Clear existing items
    let heatDropdown = document.getElementById(elementId);
    heatDropdown.innerHTML = "";

    // Add a "disabled" item for the default
    const defaultOption = document.createElement("option");
    defaultOption.text = "-- Select --";
    defaultOption.disabled = true;
    defaultOption.selected = true;
    heatDropdown.appendChild(defaultOption);

    // Adding the actual items
    myArray.forEach(
        arrayItem => {
            const option = document.createElement("option");
            let myValue = "";
            let myText = "";

            if (Array.isArray(arrayItem))
            {
                myValue = arrayItem[0];
                myText = arrayItem[1];
            }
            else
            {
                myValue = arrayItem;
                myText = arrayItem;
            }

            option.value = myValue;
            option.textContent = myText == "__empty" ? '("" or null)' : myText;
            heatDropdown.appendChild(option);
        });
}


// Shows an error in the UI
function showErrorMessage(errorMessage)
{
    // This fcn is somewhat trivial, but keeping the wrapper function in case
    // a more complex error handling mechanism is added.
    showMessageOrHideElement(ELEM_ID_ERROR_MESSAGE_SPECIFIC, errorMessage);
}


// Show a message inside an element, or hides the element if no text to show
function showMessageOrHideElement(textElementId, message)
{
    assignTextToElement(textElementId, message);

    let isDisplayed = message != undefined && message != "";
    setElementDisplay(textElementId, isDisplayed);
}


function assignTextToElement(elementId, message)
{
    let textElement = document.getElementById(elementId);
    textElement.innerText = message;
}


// Tool function to set element display
function setElementDisplay(elementId, isDisplayed)
{
    const displayValue = isDisplayed === true ? "block" : "none";
    let elementObject = document.getElementById(elementId);
    elementObject.style.display = displayValue;
}

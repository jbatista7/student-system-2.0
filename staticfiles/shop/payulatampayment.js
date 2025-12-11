// merchantId"        id="merchantId"         type="hidden"  value="508029"   >
//         <input name="accountId"         id="accountId"          type="hidden"  value="512321" >
//         <input name="description"       id="description"        type="hidden"  value="MOKKA online payments"  >
//         <input name="referenceCode"     id="referenceCode"      type="hidden"  value="Payment001" >
//         <input name="amount"            id="amount"             type="hidden"  value="130.5"   >
//         <input name="tax"               id="tax"                type="hidden"  value="0"  >
//         <input name="taxReturnBase"     id="taxReturnBase"      type="hidden"  value="0" >
//         <input name="currency"          id="currency"           type="hidden"  value="USD" >
//         <input name="signature"         id="signature"          type="hidden"  value="757d29d4fc68ed24188351ffe1343a16"  >
//         <input name="test"              id="test"               type="hidden"  value="0" >
//         <input name="buyerEmail"        id="buyerEmail"         type="hidden"  value="cliente1@mokka.com" >
//         <input name="responseUrl"       id="responseUrl"        type="hidden"  value="http://www.test.com/response" >
//         <input name="confirmationUrl"

const payuContainer = document.getElementById("idPayuButtonContainer");
const merchantIdInput = document.getElementById("merchantId");
const accountIdInput = document.getElementById("accountId");
const descriptionInput = document.getElementById("description");
const referenceCodeInput = document.getElementById("referenceCode");
const amountInput = document.getElementById("amount");
const taxInput = document.getElementById("tax");
const taxReturnBaseInput = document.getElementById("taxReturnBase");
const currencyInput = document.getElementById("currency");
const signatureInput = document.getElementById("signature");
const testInput = document.getElementById("test");
const buyerEmailInput = document.getElementById("buyerEmail");
const responseUrlInput = document.getElementById("responseUrl");
const confirmationUrlInput = document.getElementById("confirmationUrl");
const payuBtn = document.getElementById("btn-sent-payu");
const payuForm = document.getElementById("form-payu");

const csrf = document.getElementsByName("csrfmiddlewaretoken");

const alertBox = document.getElementById("alert-box");
const spinnerBox = document.getElementById("spinner-box");

document.addEventListener("DOMContentLoaded", function () {
  console.log("working!");
  //   bookingId = "";
  //   userName.textContent = "";
  //   currentLink.textContent = "";
  //   formEvent[2].value = ""; //link
  //   formEvent[3].checked = true;
  //   bookingDate.textContent = "";
  //   bookingTime.textContent = "";
  //   userName.textContent =
  //     e.event.extendedProps.student_id + " - " + e.event._def.title;
  //   bookingDate.textContent = e.event.start.toDateString();
});

payuForm.addEventListener("submit", (e) => {
  e.preventDefault();

  spinnerBox.innerHTML = '<div class="spinner-border" role="status"></div>';
  alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
                        <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>. Booking already exists. Teacher and date are busy.
                        </div>`;

  $.ajax({
    type: "POST",
    url: `/shop/${taskId}/update/`,
    data: {
      csrfmiddlewaretoken: csrf[0].value,
      teacher: teacherSelect.value,
      teacher_user_id: teacherId,
      date: dateStr + " " + timeStr,
      level: selectedLevel,
      user_id: user_idText,
      status: taskStatus,
      timezone: taskTimezone,
    },
    success: function (response) {
      spinnerBox.innerHTML = "";
      // Task already exists, lesson, teacher and date are busy, please try again
      if (response.message === "exists") {
        alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
                        <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>. Booking already exists. Teacher and date are busy.
                        </div>`;
        setTimeout(() => {
          $("#new-task-modal").modal("hide");
          alertBox.innerHTML = "";
        }, 2000);
      } else if (response.message === "duplicated task") {
        alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
                        <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>. Duplicated booking. You can only have one at a time on the same schedule.
                        </div>`;
        setTimeout(() => {
          $("#new-task-modal").modal("hide");
          alertBox.innerHTML = "";
        }, 2000);
      } else if (response.msg) {
        alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
                          <i class="dripicons-wrong me-2"></i> ${response.msg}
                          </div>`;
        console.log(response.msg);
        setTimeout(() => {
          $("#new-task-modal").modal("hide");
          alertBox.innerHTML = "";
          if (response.msg === "Booking expired") {
            window.location.reload();
          }
        }, 2000);
      } else {
        alertBox.innerHTML = `<div class="alert alert-success" role="alert">
                          <i class="dripicons-checkmark me-2"></i><strong>Success</strong>. Your booking has been updated
                                                  </div>`;
        setTimeout(() => {
          $("#new-task-modal").modal("toggle");
          alertBox.innerHTML = "";
          window.location.reload();
        }, 2000);
      }
    },
    error: function (error) {
      spinnerBox.innerHTML = "";
      alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
                              <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>.Something went wrong.
                          </div>`;
      setTimeout(() => {
        $("#add-task-modal").modal("hide");
        alertBox.innerHTML = "";
      }, 2000);
    },
  });
});

const taskForm = document.getElementById("form-event");
const privatepackForm = document.getElementById("privatepack-form");

const csrf = document.getElementsByName("csrfmiddlewaretoken");

const yesBtn = document.getElementById("btn-privatepack-event");

const alertBox = document.getElementById("alert-box");
const alertprivatepackBox = document.getElementById("alert-privatepack-box");
const spinnerBox = document.getElementById("spinner-box");
const spinnerprivatepackBox = document.getElementById(
  "spinner-privatepack-box"
);

const user_idText = JSON.parse(document.getElementById("user_id").textContent);

const taskModalTitle = document.getElementById("task-modal-title");

const lessonContainer = document.getElementById("lesson-container");

const deleteUrl = window.location.href + "delete/";

let selectedLevel = "";
let privatepackId = "";
let privatepackStatus = "";

function disableDatetimeInput(state) {
  if (state) {
    dateInput.setAttribute("disabled", true);
    timeInput.setAttribute("disabled", true);
  } else {
    dateInput.removeAttribute("disabled");
    timeInput.removeAttribute("disabled");
  }
}

function show_lesson_link(link) {
  lessonLink.setAttribute("href", link);
  if (link !== "None") {
    lessonLink.innerHTML = `<span>${link}</span>`;
  } else {
    lessonLink.innerHTML = "";
  }

  $("#lesson-link-modal").modal("show");
}

function get_privatepack_modal(id, status) {
  privatepackId = id;
  privatepackStatus = status;
  $("#get-privatepack-modal").modal("show");
}

privatepackForm.addEventListener("submit", (e) => {
  e.preventDefault();
  yesBtn.setAttribute("disabled", "");
  alertprivatepackBox.innerHTML = "";
  spinnerprivatepackBox.innerHTML =
    '<div class="spinner-border" role="status"></div>';
  $.ajax({
    type: "POST",
    url: `/shop/private-lessons/${privatepackId}/get/`,
    data: {
      csrfmiddlewaretoken: csrf[0].value,
      user: user_idText,
      status: privatepackStatus,
    },
    success: function (response) {
      spinnerprivatepackBox.innerHTML = "";
      if (response.msg) {
        alertprivatepackBox.innerHTML = `<div class="alert alert-danger" role="alert">
                <i class="dripicons-checkmark me-2"></i>${response.msg}
                </div>`;
        setTimeout(() => {
          $("#get-privatepack-modal").modal("hide");
          alertprivatepackBox.innerHTML = "";
          yesBtn.removeAttribute("disabled");
        }, 2000);
      } else {
        alertprivatepackBox.innerHTML = `<div class="alert alert-success" role="alert">
                <i class="dripicons-checkmark me-2"></i><strong>Success</strong>. Purchased package.
                </div>`;
        setTimeout(() => {
          $("#get-privatepack-modal").modal("hide");
          alertprivatepackBox.innerHTML = "";
          yesBtn.removeAttribute("disabled");
          window.location.reload();
        }, 2000);
      }
    },
    error: function (error) {
      spinnerprivatepackBox.innerHTML = "";
      alertprivatepackBox.innerHTML = `<div class="alert alert-danger" role="alert">
      <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>. Something went wrong.
      </div>`;
      setTimeout(() => {
        $("#get-privatepack-modal").modal("hide");
        alertBox.innerHTML = "";
        yesBtn.removeAttribute("disabled");
      }, 2000);
    },
  });
  //   yesBtn.removeAttribute("disabled");
});

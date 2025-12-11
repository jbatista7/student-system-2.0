const taskForm = document.getElementById("form-event");
const groupbookingForm = document.getElementById("groupbooking-form");

const csrf = document.getElementsByName("csrfmiddlewaretoken");

const yesBtn = document.getElementById("btn-groupbooking-event");

// const alertBox = document.getElementById("alert-box");
const alertgroupbookingBox = document.getElementById("alert-groupbooking-box");
// const spinnerBox = document.getElementById("spinner-box");
const spinnergroupbookingBox = document.getElementById(
  "spinner-groupbooking-box"
);

const user_idText = JSON.parse(document.getElementById("user_id").textContent);

const taskModalTitle = document.getElementById("task-modal-title");

const lessonContainer = document.getElementById("lesson-container");

const deleteUrl = window.location.href + "delete/";

let selectedLevel = "";
let groupbookingId = "";
let groupbookingStatus = "";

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

function get_groupbooking_modal(id, status) {
  groupbookingId = id;
  groupbookingStatus = status;
  $("#get-groupbooking-modal").modal("show");
}

groupbookingForm.addEventListener("submit", (e) => {
  e.preventDefault();
  yesBtn.setAttribute("disabled", "");
  alertgroupbookingBox.innerHTML = "";
  spinnergroupbookingBox.innerHTML =
    '<div class="spinner-border" role="status"></div>';
  $.ajax({
    type: "POST",
    url: `/shop/group-lessons/${groupbookingId}/get/`,
    data: {
      csrfmiddlewaretoken: csrf[0].value,
      user: user_idText,
      status: groupbookingStatus,
    },
    success: function (response) {
      spinnergroupbookingBox.innerHTML = "";
      if (response.msg) {
        alertgroupbookingBox.innerHTML = `<div class="alert alert-danger" role="alert">
                <i class="dripicons-checkmark me-2"></i>${response.msg}
                </div>`;
        setTimeout(() => {
          $("#get-groupbooking-modal").modal("hide");
          alertgroupbookingBox.innerHTML = "";
          yesBtn.removeAttribute("disabled");
        }, 2000);
      } else {
        alertgroupbookingBox.innerHTML = `<div class="alert alert-success" role="alert">
                <i class="dripicons-checkmark me-2"></i><strong>Success</strong>. Purchased package.
                </div>`;
        setTimeout(() => {
          $("#get-groupbooking-modal").modal("hide");
          alertgroupbookingBox.innerHTML = "";
          yesBtn.removeAttribute("disabled");
          window.location.reload();
        }, 2000);
      }
    },
    error: function (error) {
      spinnergroupbookingBox.innerHTML = "";
      alertgroupbookingBox.innerHTML = `<div class="alert alert-danger" role="alert">
      <i class="dripicons-wrong me-2"></i> <strong>Ups</strong>. Something went wrong.
      </div>`;
      setTimeout(() => {
        $("#get-groupbooking-modal").modal("hide");
        alertgroupbookingBox.innerHTML = "";
        yesBtn.removeAttribute("disabled");
      }, 2000);
    },
  });
});

const userPercentText = JSON.parse(
    document.getElementById("user_booking_percent").textContent
  ),
  userCreditText = JSON.parse(
    document.getElementById("user_stCredit").textContent
  ),
  userGrupalText = JSON.parse(
    document.getElementById("user_stGrupal").textContent
  );

setTimeout(() => {
  let today = new Date().toLocaleDateString();

  if (localStorage.getItem("reminder") === null) {
    if (
      userPercentText >= 90 &&
      userCreditText === 0 &&
      userGrupalText === false
    ) {
      localStorage.setItem("reminder", today);
      $("#purchase-reminder-modal").modal("show");
    }
  }

  if (localStorage.getItem("reminder") !== today) {
    if (
      userPercentText >= 90 &&
      userCreditText === 0 &&
      userGrupalText === false
    ) {
      $("#purchase-reminder-modal").modal("show");
    }
  }
}, 5000);

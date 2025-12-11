$(".datepicker").datepicker({
  format: "MM d, yyyy",
  //   format: "dd/mm/yyyy",
  startDate: "-123y",
  todayBtn: true,
  //   endDate: "20y",
  //   clearDates: true,
});

const $birthday = document.getElementById("birthday");

let dateStr = moment($birthday.value).format("MMMM D, YYYY");
$birthday.value = dateStr;

// function formatDate(date = new Date()) {
//   const year = date.toLocaleString("default", { year: "numeric" });
//   const month = date.toLocaleString("default", { month: "2-digit" });
//   const day = date.toLocaleString("default", { day: "2-digit" });

//   return [year, month, day].join("-");
// }
//https://bobbyhadz.com/blog/javascript-get-index-of-character-in-string
function isDate(dateStr) {
  const indexes = [];

  for (let i = 0; i < dateStr.length; i++) {
    if (dateStr[i] === "-") {
      indexes.push(i);
    }
  }
  if (indexes[0] === 4 && indexes[1] === 7) {
    return true;
  } else return false;
}

function dateParse(active_date_of_birth) {
  $birthday.value = moment($birthday.value).format("YYYY-MM-DD");
  //   if (active_date_of_birth == "True") {
  //     if ($birthday.value.length !== 0) {
  //       if (!isDate($birthday.value)) {
  //         let full_date = new Date(Date.parse($birthday.value));
  //         let dateStr = full_date
  //           .toLocaleDateString()
  //           .split("/")
  //           .reverse()
  //           .join("-");
  //         $birthday.value = dateStr;
  //       }
  //     }
  //   }
}

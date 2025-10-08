let yes = document.querySelector("#yes")
let no = document.querySelector("#no")
let dropDown = document.querySelector(".drop-down")

yes.addEventListener("click",()=>{
    dropDown.classList.add("open");
})

no.addEventListener("click",()=>{
    dropDown.classList.remove("open");
})
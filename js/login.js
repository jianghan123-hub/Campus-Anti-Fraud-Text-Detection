/* login.js - login helpers */
function loginCheck(){
    let uname=document.getElementById("firstname").value
    if(uname===""){
        alert("用户名不能为空")
        document.getElementById("firstname").focus()
        return false
    }
    let pwd=document.getElementById("password").value
    if(pwd===""){
        alert("密码不能为空")
        document.getElementById("password").focus()
        return false
    }
    // 简单验证，实际应与后端交互
    alert("登录成功")
    location.href="./index.html"
}

function getTime(){
   let timenow= new Date()
   let y=timenow.getFullYear();
   let x=timenow.getMonth()+1;//返回的是11，所以得加1
   let d=timenow.getDate();
   let t=timenow.getHours();
   let m=timenow.getMinutes();
   let s=timenow.getSeconds();
   let str="当前时间:"+y+'年'+x+'月'+d+'日'+t+'时'+m+'分'+s+'秒'
   document.getElementById("timearea").innerHTML=str


}

setInterval('getTime()',1000)
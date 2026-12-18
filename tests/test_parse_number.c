/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_parse_number.c                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 07:00:43 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/17 13:53:27 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

static void	test_number(const char *str)
{
	int	result;
	int	status;

	result = 0;
	status = ft_parse_number(str, &result);
	if (status)
		printf("%s -> OK: %d\n", str, result);
	else
		printf("%s -> ERROR\n", str);
}

int	main(void)
{
	test_number("42");
	test_number("-42");
	test_number("+42");
	test_number("0");
	test_number("2147483647");
	test_number("-2147483648");
	test_number("2147483648");
	test_number("-2147483649");
	test_number("12abc");
	test_number("");
	test_number("+");
	test_number("-");
	return (0);
}
